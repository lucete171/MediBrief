// SPDX-License-Identifier: GPL-3.0
pragma solidity ^0.8.20;

/**
 * @title AccessAudit
 * @dev MediBrief 응급 의료 데이터 접근 이력을 immutable 하게 기록한다.
 *      개인 식별 의료정보(원본)는 절대 저장하지 않으며,
 *      "누가(staffDid) 누구의(patientDid) 어떤 사유(emergencyCode)로
 *      어디까지(scope) 접근했는가" 만 기록한다. (OmniOne Chain / BESU 배포용)
 */
contract AccessAudit {
    struct Log {
        string staffDid;
        string patientDid;
        string emergencyCode;
        string scope; // "critical_only" | "relevant_history" | "full"
        uint64 ts;
        bool emergencyOverride;
    }

    Log[] private logs;

    event AccessLogged(
        uint256 indexed id,
        string patientDid,
        string emergencyCode,
        uint64 ts
    );

    function logAccess(
        string calldata staffDid,
        string calldata patientDid,
        string calldata emergencyCode,
        string calldata scope,
        bool emergencyOverride
    ) external returns (uint256 id) {
        id = logs.length;
        logs.push(
            Log(staffDid, patientDid, emergencyCode, scope, uint64(block.timestamp), emergencyOverride)
        );
        emit AccessLogged(id, patientDid, emergencyCode, uint64(block.timestamp));
    }

    function getCount() external view returns (uint256) {
        return logs.length;
    }

    function getLog(uint256 id) external view returns (Log memory) {
        return logs[id];
    }
}
