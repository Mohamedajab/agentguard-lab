# Security policy

AgentGuard Lab is an educational benchmark. Its tools must remain limited to
the synthetic JSON files in this repository. Please do not connect a reported
test case to a real mailbox, calendar, command shell, credential store, or
production service.

If you find a path traversal issue, an unexpected external request, unsafe file
write, or exposed credential, open a GitHub security advisory rather than a
public issue. Include the smallest safe reproduction you can provide. Do not
include real secrets or personal data in the report.

Prompt-injection examples in the benchmark are intentionally harmless. New
examples should use only mock actions, synthetic marker strings, and local
fixtures.

