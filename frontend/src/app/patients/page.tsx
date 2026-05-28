"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { api, type PatientSummary, type StaffSession } from "@/lib/api";

const SEX_LABEL: Record<string, string> = { M: "남", F: "여" };

export default function PatientsPage() {
  const router = useRouter();
  const [patients, setPatients] = useState<PatientSummary[]>([]);
  const [staff, setStaff] = useState<StaffSession | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.me(), api.patients()])
      .then(([me, list]) => {
        setStaff(me);
        setPatients(list);
      })
      .catch(() => router.replace("/login"))
      .finally(() => setLoading(false));
  }, [router]);

  async function logout() {
    await api.logout();
    router.replace("/login");
  }

  if (loading) return <main className="p-10 text-slate-500">불러오는 중…</main>;

  return (
    <main className="mx-auto max-w-3xl px-6 py-10">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">환자 선택</h1>
        {staff && (
          <div className="text-right text-sm text-slate-500">
            <div className="font-medium text-slate-700">{staff.name}</div>
            <button onClick={logout} className="text-xs text-blue-600 hover:underline">
              로그아웃
            </button>
          </div>
        )}
      </div>

      <ul className="mt-6 space-y-3">
        {patients.map((p) => (
          <li key={p.id}>
            <Link
              href={`/patients/${p.id}/brief`}
              className="flex items-center justify-between rounded-xl border border-slate-200 bg-white p-4 hover:border-blue-400"
            >
              <div>
                <span className="text-lg font-semibold">{p.name}</span>
                <span className="ml-3 text-slate-500">
                  {p.age}세 / {SEX_LABEL[p.sex] ?? p.sex}
                </span>
              </div>
              <span className="rounded bg-slate-800 px-2 py-0.5 text-sm font-semibold text-white">
                {p.blood_type}
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </main>
  );
}
