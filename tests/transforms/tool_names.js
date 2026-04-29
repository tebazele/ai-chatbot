// Returns a JSON string of tool NAMES called by the model, e.g.
//   ["get_customer_list","get_jobs_by_customer"]
// Lets a `contains` assertion verify a specific tool fired without writing
// a custom assertion per tool.
//
// Note: at the assertion-level transform, promptfoo passes context as
// {vars, prompt, metadata} — `metadata` is the provider response metadata
// directly, NOT nested under `providerResponse`.
module.exports = (output, ctx) => {
  const calls = ctx?.metadata?.tools_called || [];
  return JSON.stringify(calls.map(t => t.name));
};
