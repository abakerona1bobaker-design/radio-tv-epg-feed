# Radio TV EPG Feed

This repository builds and publishes a combined XMLTV programme guide for the Internet TV & Radio app.

## Sources used

- **Broadcast Atlas**: broad international XMLTV coverage, used as the base guide.
- **Pluto TV**: additional schedules from the Matthuisman Pluto TV XMLTV feed (`i.mjh.nz/PlutoTV/all.xml.gz`); downloaded and validated on each refresh, then merged before the other provider guides.
- **Russian TV**: additional Russia schedules from EPG.pw (`epg_RU.xml.gz`) and EPG.ONE (`ru2.xml.gz`); both are downloaded and validated on each refresh, then merged after the existing local sources so established channel schedules keep priority.
- **Asia-Pacific EPG**: Australia, New Zealand, Japan, South Korea, Hong Kong, Taiwan, Singapore, Malaysia, Indonesia, Philippines, India, and Vietnam. EPG.pw feeds are used where listed, with Wanwei EPG as an additional Japan/South Korea/Singapore/Malaysia source.
- **Asia-Pacific IPTV**: country M3U playlists for Australia, New Zealand, Japan, South Korea, China, Hong Kong, Taiwan, Singapore, Malaysia, Indonesia, Philippines, Vietnam, and India, plus a combined Asia-Pacific playlist. These are fetched from the public iptv-org project, checked for M3U structure, and published under `public/iptv/`.
- **Al Jazeera**: Arabic and English schedules.
- **Shahid/MBC**: Arabic MBC schedules, including IDs such as `MBC1.ae@SD`, `MBC2.ae@SD`, `MBC3.ae@SD`, `MBC4.ae@SD`, and `MBCAction.ae@SD`.
- **beIN**: existing Arabic beIN and Al Kass schedules from the `bein.com` collector.
- **Regional providers**: Elcinema, Rotana, beIN Sports MENA, SNRT Morocco, Roya TV, ART Online, and Chada TV.
- **Remaining upstream sites**: the refresh workflow also attempts every other site folder that has a `*.config.js` collector, limited to Arabic and English channels. The ten curated regional sources above are excluded from this broad pass because they already have dedicated collection and channel-mapping steps.

The regional provider configurations and their selected channel maps are stored under `sources/sites/` and copied into the upstream `iptv-org/epg` collector before each run. The curated Animal Planet US East channel map is stored in `sources/animal-planet-us.channels.xml` and collected as an independent best-effort source. The regional channel list is built at run time: blank XMLTV IDs are discarded, duplicate IDs are resolved by provider priority, and IDs already covered by the Al Jazeera/Shahid or existing beIN sources are excluded. Rotana and Roya are preferred over Elcinema for their shared channel IDs because they are the direct provider sources.

The collector engine itself is checked out from `iptv-org/epg` at run time. Regional collection is allowed to fail partially so one unavailable provider cannot stop the other providers or prevent the previous guide from being retained.

The merge inserts local schedules first so they take precedence for duplicate channel/time slots, then uses Broadcast Atlas to fill other channels. Gzip feeds are decompressed before XML parsing. A failed or suspiciously small refresh does not replace a previously good guide.

## First run

1. Open the **Actions** tab in this GitHub repository.
2. Select **Refresh EPG**.
3. Click **Run workflow**, then confirm **Run workflow**.
4. Wait for the job to finish. It will commit `public/guide.xml` when a valid guide is ready.
5. Cloudflare Workers Builds should then deploy the updated guide automatically.

The workflow also refreshes twice daily (02:17 and 14:17 UTC).

## Feed URL

```
https://radio-tv-epg-feed.abakerona1-bobaker.workers.dev/guide.xml
```

Use this URL as the XMLTV/EPG URL in the app. It is hosted online; your PC does not need to remain on.

## Build and validation

Cloudflare runs `npm run build`, which validates the published XMLTV file.

## Notes

- EPG schedules are programme metadata only; they do not provide or authorize live TV streams.
- Asia-Pacific IPTV playlists contain publicly listed streams; availability, language, regional restrictions, and channel quality vary. A playlist entry is not a guarantee that a stream will play in every country or network.
- IPTV playlist index: `https://radio-tv-epg-feed.abakerona1-bobaker.workers.dev/iptv/index.json`. Individual playlists use `/iptv/au.m3u`, `/iptv/nz.m3u`, `/iptv/jp.m3u`, `/iptv/kr.m3u`, and the other two-letter country codes; the combined Asia-Pacific playlist is `/iptv/apac.m3u`.
- Broadcast Atlas and the upstream EPG project retain their own source attribution in their respective source data and documentation.
- Some providers may temporarily return no schedules or block automated requests. Their failures are isolated from the other providers; the previous valid guide is protected by the merge checks.
- The Russian feeds currently publish programme metadata in Russian. Adding those feeds expands Russian channel coverage but does not itself translate programme titles into English; English translation needs a separate translation stage.
- Some `epgshare01.online` channel lists have blank `xmltv_id` fields. They are not merged blindly because that could create guide entries that do not match the app's playlist IDs.
- The broad upstream pass is best-effort: providers can block automated requests, return no Arabic/English channels, or fail individually. Its output is merged only when it contains a valid XMLTV document; local provider schedules retain priority and duplicate channel/time slots are discarded.
