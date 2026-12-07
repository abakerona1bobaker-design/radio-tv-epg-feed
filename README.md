# Radio TV EPG Feed

This repository builds and publishes a combined XMLTV programme guide for the Internet TV & Radio app.

## Sources used

- **Broadcast Atlas**: broad international XMLTV coverage, used as the base guide.
- **Local Al Jazeera configuration**: Arabic and English Al Jazeera schedules.
- **Local Shahid/MBC configuration**: Arabic MBC schedules, including IDs such as `MBC1.ae@SD`, `MBC2.ae@SD`, `MBC3.ae@SD`, `MBC4.ae@SD`, and `MBCAction.ae@SD`.
- **Local beIN configuration**: Arabic beIN and Al Kass schedules. Only channels with a known XMLTV ID are included, so unknown IDs do not create misleading playlist matches.

The selected local site configurations and channel mapping files are stored under `sources/sites/` and copied into the collector before each run. The collector engine itself is checked out from `iptv-org/epg` at run time.

The merge keeps the local provider schedule when the same channel/time slot appears in more than one source, and uses Broadcast Atlas to fill other channels. Gzip feeds are decompressed before XML parsing. A failed or suspiciously small refresh does not replace a previously good guide.

## First run

1. Open the **Actions** tab in this GitHub repository.
2. Select **Refresh EPG**.
3. Click **Run workflow**, then confirm **Run workflow**.
4. Wait for the job to finish. It will commit `public/guide.xml` when a valid guide is ready.
5. Cloudflare Workers Builds should then deploy the updated guide automatically.

The workflow also refreshes twice daily (02:17 and 14:17 UTC).

## Feed URL

After the first successful Cloudflare deployment:

```
https://radio-tv-epg-feed-deploy.abakerona1-bobaker.workers.dev/guide.xml
```

Use this URL as the XMLTV/EPG URL in the app. It is hosted online; your PC does not need to remain on.

## Build and validation

Cloudflare runs `npm run build`, which validates the published XMLTV file. Before the first refresh, it allows the Worker to deploy without a guide; the feed URL becomes useful after the first successful workflow run.

## Notes

- EPG schedules are programme metadata only; they do not provide or authorize live TV streams.
- Broadcast Atlas and the upstream EPG project retain their own source attribution in their respective source data and documentation.
- Some local `epgshare01.online` channel lists have blank `xmltv_id` fields. They are not merged blindly because that could create guide entries that do not match the app's playlist IDs.
