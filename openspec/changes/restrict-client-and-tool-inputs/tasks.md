## 1. Implementation
- [x] 1.1 Update transport, file, workbench and test runner policies
- [x] 1.2 Add regression tests for origin checks, path resolution and HTML output
- [x] 1.3 Run the reactor with JDK 17 and 21 before enabling AtomPub 1.1 (755 tests each, four skipped, no failures)
- [x] 1.4 Compare ten CodeQL 2.27.7 rules in Java source mode with the release baseline (50 matching results before, zero after)
- [x] 1.5 Exercise all three transports against a loopback TLS server with trusted and untrusted certificates, hostname mismatch, redirection and client authentication on Java 17 and 21
- [x] 1.6 Verify the sample login issue against the baseline and record the decision to keep its activation separate
