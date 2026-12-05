# SEC-003: NovaPay PCI-DSS Vault Tokenization Standard

- **Document ID:** 07-novapay-pci-dss-tokenization-standard
- **Date:** 2025-05-12
- **Project:** NovaPay Security
- **Author:** Amara Okafor (Principal Security Architect)

## Standard
All NovaPay payment flows must exchange raw card numbers (PAN) at the **Edge Tokenizer Proxy** for opaque vault tokens (`tok_np_<uuid>`) before requests enter internal checkout, ledger, or notification services.

- **Prohibited:** Logging, caching in Redis, or persisting raw PAN/CVV outside the HSM Card Vault.
- **Audit Control:** Automated log scrubbers fail CI builds if Luhn-valid 16-digit patterns appear in structured telemetry.
