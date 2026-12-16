# CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Tasks run producer first; a checked task has landed.

- [x] T001 [US1] CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R001 Default content.
- [x] T002 [US2] CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R002 Declare access contracts for the competency reads of technitium-dns-mcp.
- [x] T003 [US1] CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R004 The pack extends only the core ontology.
- [ ] T004 [US1] CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R005.1 Regenerate the client and the served surface from the pinned Technitium DNS Server route table so the 185 unbound operations are served; bound test `tests/test_surface_contracts.py::test_every_unbound_operation_is_served` (planned).
- [ ] T005 [US1] CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R006 Serve the surface through the package aggregator: keep the declaration module as the re-export, keep the served surface byte-identical and bind the differential test.
- [ ] T006 [US1] CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R007 Commit the narration source (docs/video/script.json + scene.json) and the scene content digest record.
- [ ] T007 [US1] CONN-TECHNITIUM-DNS-MCP-CONNECTOR-CONTENT-R008 Bind the contract test, embed the video by release asset URL in README.md and keep the digest record in step with the sources.
