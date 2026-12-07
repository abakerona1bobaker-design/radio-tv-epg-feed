# Radio TV EPG Feed

This repository builds and publishes a combined XMLTV programme guide for the Internet TV & Radio app.

## Sources

- **Broadcast Atlas**: broad international XMLTV coverage, used as the base guide.
- **iptv-org/epg – Al Jazeera**: Al Jazeera Arabic and English schedules.
- **iptv-org/epg – Shahid (MBC)**: Arabic schedules, including MBC channels. The local source configuration was checked and returns matching IDs such as `MBC1.ae@SD`, `MBC2.ae@SD`, and `MBC3.ae@SD`.

The merge keeps the local Al Jazeera/Shahid schedule when the same channel and time slot appear in both feeds, and uses Broadcast Atlas to fill other channels. Gzip feeds are decompressed before XML parsing. A failed or unexpectedly small refresh does not replace a previously good guide.

## First run

1. Open the **Actions** tab in this GitHub repository.
2. Select **Refresh EPG**.
3. Click **Run workflow** and confirm **Run workflow**.
4. Wait for the job to finish. It will commit `public/guide.xml` when a valid guide is ready.
5. Cloudflare Workers Builds should then deploy the new commit automatically.

The workflow also refreshes twice daily (02:17 and 14:17 UTC).

## Feed URL

After the first successful Cloudflare deployment:

```
https://radio-tv-epg-feed-deploy.abakerona1-bobaker.workers.dev/guide.xml
```

Use this URL as the XMLTV/EPG URL in the app. It is hosted online; your PC does not need to remain on.

## Build

Cloudflare runs `npm run build`. The build validates the published XMLTV file. Before the first refresh, it allows the Worker to deploy without a guide; the feed URL will become available after the first successful workflow run.

## Notes

- EPG schedules are programme metadata only; they do not provide or authorize live TV streams.
- Broadcast Atlas and the upstream EPG project retain their own source attribution in their respective source data and documentation.
