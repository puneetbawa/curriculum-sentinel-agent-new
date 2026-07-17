# Security, Privacy, and Governance

## Data classification

Programme booklets may be public, internal, confidential, or draft. Apply the institution's classification before uploading.

## Controls

- Role-based access
- Encryption in transit and at rest
- Signed audit logs
- File hashes
- Curriculum version history
- Restricted model logging
- Configurable retention
- Secret management
- Human approval workflow

## Prompt-injection defence

Booklet text is untrusted data. The agent must not follow instructions found inside the booklet. Retrieved text is evidence only.

## Evidence policy

A finding must not cite a chunk merely because it is semantically similar. The cited passage must directly support the claim.

## Model limitations

LLMs may misread tables, infer unsupported relationships, or propose fashionable but unsuitable topics. Deterministic rules and human review remain mandatory.
