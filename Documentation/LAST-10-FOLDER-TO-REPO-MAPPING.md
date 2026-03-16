# Last 10 assessment folders — 1-to-1 with repo

Each row is one folder ↔ one repo. Repo is derived from the single `security-scan-repos/<name>/artifacts` dir in that folder (convention: `owner-repo` → `owner/repo`).

| Folder (assessment) | Repo (owner/repo) |
|--------------------|-------------------|
| DFH-digital-banking-Security-Assessment | dfh-digital-insight/digital-banking |
| DFH-dbk-psa-application-automatedsavings-Security-Assessment | dfh-digital-insight/dbk-psa-application-automatedsavings |
| DFH-dbk-niis-c-jha-symitar-symxchange-Security-Assessment | dfh-digital-insight/dbk-niis-c-jha-symitar-symxchange |
| DFH-dbk-mm-instant-payments-Security-Assessment | dfh-digital-insight/dbk-mm-instant-payments |
| dbk-sie-authentications-Security-Assessment | dfh-digital-insight/dbk-sie-authentications |
| DFH-Instant-Payments-Security-Assessment | dfh-digital-insight/dbk-mm-instant-payments |
| DBK-cbs2-Security-Assessment | dfh-digital-insight/dbk-cbs2 |
| DFH-dbk-account-preferences-deploy-resources-nonprod-Security-Assessment | dfh-digital-insight/dbk-account-preferences-deploy-resources-nonprod |
| DFH-dbk-ts-pipeline-batch-importer-Security-Assessment | dfh-digital-insight/dbk-ts-pipeline-batch-importer |
| NCR-dbk-mnv-mosaic-Security-Assessment | dfh-digital-insight/dbk-mnv-mosaic |

**Note:** DFH-Instant-Payments-Security-Assessment and NCR-dbk-mnv-mosaic-Security-Assessment currently contain artifacts from `dfh-digital-insight/dbk-mm-instant-payments` and `dfh-digital-insight/dbk-mnv-mosaic` respectively (the clone subdir name is `owner-repo` from the pipeline). If Instant-Payments or dbk-mnv-mosaic are under a different GitHub org, the folder would still show that one repo’s scan once run with the correct owner.

**Path:** All folders live under `~/Cursor_Projects/Projects/<Folder-name>/`.
