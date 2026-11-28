# Changelog

## v0.3.3 (2026-11-28)

### Fixes

- The `Latest Statement PDF URL` sensor no longer shows "unknown". Its state was set to the signed PDF link, which is longer than the 255 characters Home Assistant allows for a state, so Home Assistant rejected it. The state now holds the short authenticated route, `/api/ejoburg_bridge/documents/<entry_id>/<document_id>`.
- Because of this, the example dashboard's "Statement PDF Status" card now correctly shows when the latest statement is cached, instead of always saying "No cached statement yet".

The signed link you can click is still in the `latest_local_pdf_url` attribute and in each statement row's `local_pdf_url`, so dashboard links work as before.

## v0.3.2 (2026-11-27)

### Security fix: please update

Releases up to **v0.2.6** cached statement PDFs and tariff files in `www/ejoburg_bridge/`. Home Assistant serves that folder at `/local/` **without authentication**, so anyone who could reach your Home Assistant and guess a file name could download your municipal statements.

**v0.3.2 fixes this completely:**

- Statements and tariff files are now stored privately in `ejoburg_bridge/<entry_id>/` (outside `www`).
- Dashboard links point to an **authenticated** endpoint, `/api/ejoburg_bridge/documents/...`, using short-lived signed URLs.
- **New:** on startup the integration **automatically deletes** the PDF/CSV/JSON files older versions left in `www/ejoburg_bridge/` and removes the folder when empty. Unrelated files are never touched. A warning in the log reports how many files were removed.

If [Spook](https://github.com/frenck/spook) showed a *"Files anyone can download: /local/ejoburg_bridge/"* repair, it will clear after updating and restarting.

### New: CoJ App backend with automatic fallback

- New **Automatic** data source (default) uses the first-party CoJ App API and transparently falls back to the e-Joburg portal for portal-only accounts. The last working backend is remembered per entry.
- The CoJ App logs in with the **email or mobile number** registered on the app and the **same password** as the portal.
- The CoJ App source needs the app-level client credential, which you enter in the integration options. If you leave it blank, Automatic simply uses the portal.
- The legacy **Portal** backend is still available as an explicit option.
- In CoJ App mode, tariffs come from the cached/bundled CSV.

### Improvements

- Statement PDFs are validated and written atomically, so failed downloads no longer leave corrupt or HTML "PDFs" behind.
- Statement history is fetched once per refresh, with summary metadata derived from it (fewer portal requests).
- Internal modules renamed for clarity (`portal_api`, `coj_app_api`, `statement_parser`). The test suite is expanded.

### Upgrading

1. Update via HACS and **restart** Home Assistant.
2. If you use the example dashboard, keep using the `local_pdf_url` / `local_csv_url` attributes; they now contain the authenticated links. Hard-coded `/local/ejoburg_bridge/...` links will no longer work.
3. Optionally reconfigure the integration to choose the data source (Automatic, CoJ App or Portal) and add the CoJ App client credential.

---

Thanks to **Justin Porteous** for reporting the exposed files.


## v0.2.6 (2026-05-19)

- Maintenance release: version bump and documentation fixes.
