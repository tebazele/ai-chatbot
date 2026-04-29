// Pulls the executed SQL out of the provider's metadata and uppercases it.
// JS regex has no inline `(?i)` flag, so we normalize once here and let
// assertions match plain uppercase patterns like \bCOUNT\b.
//
// Note: at the assertion-level transform, promptfoo passes context as
// {vars, prompt, metadata} — `metadata` is the provider response metadata
// directly, NOT nested under `providerResponse`.
module.exports = (output, ctx) => {
  const sql = ctx?.metadata?.sql_executed || '';
  return String(sql).toUpperCase();
};
