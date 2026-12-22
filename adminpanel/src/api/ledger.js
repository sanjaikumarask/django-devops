import apiClient from "./client";

/* =======================
   PAYOUT LISTS
======================= */

export const getPendingPayouts = async () => {
  const res = await apiClient.get("/admin/ledger/pending/");
  return res.data;
};

export const getSettledPayouts = async () => {
  const res = await apiClient.get("/admin/ledger/settled/");
  return res.data;
};

/* =======================
   PAYOUT ACTIONS
======================= */

// ✅ SETTLE
export const settlePayout = async (ledgerId, settlementReference) => {
  const res = await apiClient.post(
    `/admin/ledger/${ledgerId}/settle/`,
    { settlement_reference: settlementReference }
  );
  return res.data;
};

// ❌ FAIL
export const failPayout = async (ledgerId, failureReason) => {
  const res = await apiClient.post(
    `/admin/ledger/${ledgerId}/fail/`,
    { failure_reason: failureReason }
  );
  return res.data;
};

// 🔁 RETRY
export const retryPayout = async (ledgerId) => {
  const res = await apiClient.post(
    `/admin/ledger/${ledgerId}/retry/`
  );
  return res.data;
};
