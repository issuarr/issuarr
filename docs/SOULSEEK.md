# Using Soulseek (slskd)

Issuarr can search the [Soulseek](https://www.slsknet.org/) peer-to-peer network through [slskd](https://github.com/slskd/slskd), a Soulseek client with a web API. slskd downloads the file from the peer who shares it, and Issuarr then files it like any other download. You don't need Usenet or a torrent client for this.

## 1. Set up slskd

1. Install slskd and log it in to Soulseek with your Soulseek account. Its default web address is `http://localhost:5030`.
2. Give Issuarr an API key. In slskd's settings (the `slskd.yml` file), add a key under `web > authentication > api_keys`, with read and write access:

   ```yaml
   web:
     authentication:
       api_keys:
         issuarr:
           key: a-long-random-key-of-16-or-more-characters
           role: readwrite
   ```

   Restart slskd after changing the file.

## 2. Set up Issuarr

1. Go to **Settings > Search providers > Soulseek** and turn on **Search Soulseek through slskd**.
2. **Address:** slskd's web address, for example `http://slskd:5030`.
3. **API key:** the key from step 1.
4. **slskd download folder, as Issuarr sees it:** where slskd saves finished files, from Issuarr's side (see below).
5. Press **Test slskd**. It says whether slskd answered, accepted the key and is logged in to Soulseek. Then save.
6. Soulseek joins the end of **Search order**. Move it where you want it, for example after your Usenet indexers.

## 3. The download folder

slskd saves into its own download folder (`directories > downloads` in its settings), by default in a subfolder named after the folder the peer shared the file from. Issuarr doesn't move or pick that folder; it only needs to see it.

If both run in Docker, mount the same host folder in both containers. The paths inside them can differ:

```yaml
services:
  issuarr:
    image: ghcr.io/issuarr/issuarr:latest
    volumes:
      - /path/to/downloads:/downloads
  slskd:
    image: slskd/slskd
    volumes:
      - /path/to/downloads/slskd:/app/downloads
```

Here slskd saves to `/app/downloads`, which Issuarr sees as `/downloads/slskd`, so `/downloads/slskd` is the folder to enter in Issuarr. Issuarr looks for each finished file in the peer's subfolder first, then directly in the folder, then a few folders deep, so it still finds files when slskd's subfolder setting is changed. When slskd renames a file because one of the same name is already there, Issuarr finds it too.

The user Issuarr runs as (`PUID`/`PGID` in Docker) must be able to read and rename the files.

## How a search works

- Issuarr asks slskd to search for the series name, issue number and year, then for the name and issue number. Each search listens for answers for 20 seconds.
- Only `.cbz`, `.cbr` and `.cb7` files are looked at. Files a peer shares only with friends are skipped.
- Peers with a free upload slot are tried first, then the shortest queue, then the fastest upload. The files then go through Issuarr's usual matching (series name, issue number, year, size limits, ignored words). The log says what was searched, what came back, and which file was accepted.
- If nothing matches, the search goes on to the next provider in **Search order**.
- Issuarr removes its own searches from slskd's search list when it's done with them.

## After a match

- Issuarr queues the file at slskd from that peer and marks the issue **Snatched**. The grab shows in **Downloads > Queue**, with slskd's progress or queue place.
- Every minute Issuarr asks slskd about the transfers it queued. Transfers you queued yourself in slskd are never touched or filed by Issuarr.
- When a transfer finishes, Issuarr finds the file, adds the issue mark to its name, and sends it to post-processing.
- When slskd gives up on a transfer (the peer rejected it, went offline, or it errored), or it's removed in slskd, the issue goes back to **Wanted**. With failed download handling on, the issue is marked **Failed** instead, and that file from that peer is skipped next time.
- If a finished file doesn't show up in the download folder within an hour, the grab counts as failed and the log says which folder Issuarr looked in.

Soulseek peers can keep you in their queue for a long time. Issuarr waits as long as slskd does.
