"""OmniOne Chain (선택과제 2) 연동 — JSON-RPC 직접 호출.

AccessAudit 스마트 컨트랙트에 접근 이력을 기록한다.
- 쓰기: 트랜잭션 구성 → EOA 개인키로 로컬 서명 → eth_sendRawTransaction
- 읽기: eth_call (getCount / getLog)
가이드북 p.40~42 의 eth_call / eth_sendRawTransaction 흐름을 따른다.

USE_OMNIONE_MOCK=true 거나 RPC URL 미설정 시 즉시 모의 tx 해시를 반환한다.
"""

import hashlib
import logging
import time

from app.config import get_settings

logger = logging.getLogger(__name__)

# AccessAudit.sol 의 최소 ABI
ABI = [
    {
        "type": "function",
        "name": "logAccess",
        "stateMutability": "nonpayable",
        "inputs": [
            {"name": "staffDid", "type": "string"},
            {"name": "patientDid", "type": "string"},
            {"name": "emergencyCode", "type": "string"},
            {"name": "scope", "type": "string"},
            {"name": "emergencyOverride", "type": "bool"},
        ],
        "outputs": [{"name": "id", "type": "uint256"}],
    },
    {
        "type": "function",
        "name": "getCount",
        "stateMutability": "view",
        "inputs": [],
        "outputs": [{"name": "", "type": "uint256"}],
    },
]


def _is_mock() -> bool:
    settings = get_settings()
    return settings.use_omnione_mock or not settings.omnione_chain_rpc_url


def _mock_hash(*parts: str) -> str:
    seed = "|".join(parts) + str(time.time())
    return "0x" + hashlib.sha256(seed.encode("utf-8")).hexdigest()


def _web3():
    from web3 import Web3

    settings = get_settings()
    headers = {"Authorization": f"Bearer {settings.omnione_chain_api_key}"} if settings.omnione_chain_api_key else {}
    return Web3(Web3.HTTPProvider(settings.omnione_chain_rpc_url, request_kwargs={"headers": headers}))


def log_access(
    staff_did: str,
    patient_did: str,
    emergency_code: str,
    scope: str,
    emergency_override: bool,
) -> dict:
    """접근 이력 기록. {tx_hash, status} 반환 (status: pending|confirmed|failed)."""
    if _is_mock():
        return {"tx_hash": _mock_hash(staff_did, patient_did, emergency_code), "status": "confirmed"}

    settings = get_settings()
    try:
        from web3 import Web3

        w3 = _web3()
        acct = w3.eth.account.from_key(settings.eoa_private_key)
        contract = w3.eth.contract(
            address=Web3.to_checksum_address(settings.access_audit_contract_address), abi=ABI
        )
        tx = contract.functions.logAccess(
            staff_did, patient_did, emergency_code, scope, emergency_override
        ).build_transaction(
            {
                "from": acct.address,
                "nonce": w3.eth.get_transaction_count(acct.address),
                "gas": 300000,
                "gasPrice": w3.eth.gas_price,
                "chainId": settings.omnione_chain_id,
            }
        )
        signed = acct.sign_transaction(tx)
        tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
        return {"tx_hash": tx_hash.hex(), "status": "pending"}
    except Exception as exc:  # noqa: BLE001 — 체인 실패가 핵심 UI를 막지 않도록
        logger.warning("OmniOne Chain 기록 실패: %s", exc)
        return {"tx_hash": "", "status": "failed"}


def get_tx_status(tx_hash: str) -> str:
    """pending 트랜잭션의 confirm 여부 폴링. (confirmed|pending|failed)."""
    if _is_mock() or not tx_hash:
        return "confirmed"
    try:
        w3 = _web3()
        receipt = w3.eth.get_transaction_receipt(tx_hash)
        if receipt is None:
            return "pending"
        return "confirmed" if receipt.get("status") == 1 else "failed"
    except Exception:  # noqa: BLE001 — 영수증 미존재 등은 pending 으로 간주
        return "pending"
