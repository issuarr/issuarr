# Changelog

What changed in Issuarr, newest first. Each line ends with the commit that made the change; click it to see the code.

Releases come from the `main` branch and are the `latest` Docker image. Changes land on the `dev` branch first and are in the `dev` image before they are released.

## Unreleased (on dev)

- [fix] AirDC++ now searches each issue once. Before, an issue with a one- or two-digit number ran the same hub searches two or three times in a row, adding several minutes per issue. ([`9310d41`](https://github.com/issuarr/issuarr/commit/9310d41))
- [feat] Soulseek can be a search provider, through the slskd client (issue #288). Turn it on in Settings > Search providers > Soulseek with slskd's address, an API key and where its download folder is from Issuarr's side, and use Test slskd. A match is queued at slskd and the issue is marked Snatched; Downloads > Queue shows its progress, and the finished file is filed like any other download. If slskd gives up on it, the issue goes back to Wanted. Downloads you start in slskd yourself are left alone. See the new Soulseek guide. ([`119fc66`](https://github.com/issuarr/issuarr/commit/119fc66))
- [feat] Library > Unmatched: Match folder to series now also offers Use this folder as the series folder. The series uses the folder you're looking at from then on, new downloads of it are filed there, and no file is moved or renamed; the series is rechecked so the files count as its issues. The confirmation shows the series and the folder, and warns when the series' old folder still holds issue files (issue #289). ([`e2f7772`](https://github.com/issuarr/issuarr/commit/e2f7772))
- [feat] Library check can now act on several files at once: tick the files, or use Select all, and choose Download again, Remove, Unwrap or Repack to .cbz. Files a choice doesn't apply to, such as a file not matched to an issue, are left as they are and counted in the message. ([`3c5ec6c`](https://github.com/issuarr/issuarr/commit/3c5ec6c))
- [fix] Testing the SABnzbd connection now works with SABnzbd-compatible downloaders like nzbfast, which don't send the API key back. Before, a correct key showed "Invalid API Key provided" (issue #284). ([`9c64b81`](https://github.com/issuarr/issuarr/commit/9c64b81))
- [fix] "Want and search missing" on a story arc now marks the arc's issues as Wanted in your library, so they show on the Wanted page and stay Wanted after "Match with library". Before, only the arc's own list changed and the issues stayed Skipped. ([`6a5a52b`](https://github.com/issuarr/issuarr/commit/6a5a52b))
- [fix] Match a file now shows the ComicVine cover of an annual kept with its series, the same as for an issue. Annuals added before this update get their cover from ComicVine the first time it's shown (issue #274). ([`29b0166`](https://github.com/issuarr/issuarr/commit/29b0166))

## 0.12.0 (16 November 2026)

### Downloads and download clients

- [feat] Issuarr checks qBittorrent, SABnzbd and NZBGet every minute for items in its category, including ones you added yourself, and shows them in the Downloads queue as Added by you. When one finishes, each comic whose name matches an issue on your watchlist is filed; one that matches nothing waits in the queue as Needs a choice. qBittorrent grabs Issuarr sent are now filed when they finish too. Downloads has a Refresh button and shows when each client was last checked, and Tasks lists Check download clients with Run now. Turn it off or change how often it checks under Settings > Files & post-processing. ([`6454388`](https://github.com/issuarr/issuarr/commit/6454388))
- [feat] Deluge, Transmission, rTorrent and uTorrent are watched too: items with Issuarr's label (for Transmission, in its download folder), including ones you added yourself, show in the Downloads queue and are filed when they finish. Issuarr's own torrent grabs are filed the same way, unless Auto-snatch or local torrent post-processing already fetches them. ([`42a506a`](https://github.com/issuarr/issuarr/commit/42a506a))
- [feat] Downloads you added to a client have a Choose match button in Downloads, even while they're still downloading. Pick the series from your watchlist or ComicVine (a ComicVine link works too, and a series that isn't on your watchlist is added). The download is filed as that series' issues when it finishes, and the issue it names is marked Snatched so search doesn't grab it again. A download whose filing didn't finish now stays in the queue as Not filed instead of disappearing. ([`9b0f5b0`](https://github.com/issuarr/issuarr/commit/9b0f5b0))
- [feat] Failed and stalled downloads are handled. A torrent Issuarr grabbed that fails at the client is blocked on Downloads > Failed and searched again (with Handle failed downloads and retrying on), and "Remove failed torrents" takes it out of the client. A torrent with no progress for 30 minutes shows as Stalled in Downloads, and "Give up on stalled torrents after" (off unless you set it) treats Issuarr's own stalled grabs as failed. Downloads > Failed says why each release was blocked and has Search again and Skip issue. Downloads you added and grabs Issuarr sent to a client have a Remove button that can delete the files, block the release, skip the issue, or move a torrent to the label after filing instead. ([`4ec4c71`](https://github.com/issuarr/issuarr/commit/4ec4c71))
- [feat] Downloads can leave your client once they're filed. "Remove torrents once they're filed and done seeding" (Settings > Download clients > Torrents) removes a torrent with its files only after every comic in it is filed and your client has stopped it at its seed ratio or time limit. "Label after filing" moves a filed torrent to another label or category instead. NZBGet gets a matching remove switch, and SABnzbd's now also applies to downloads you added yourself. Files are kept when filing uses soft links, and a download with comics that weren't filed is never removed. ([`f4cff4c`](https://github.com/issuarr/issuarr/commit/f4cff4c))
- [fix] With both "Remove finished downloads from SABnzbd" and "Remove failed downloads from SABnzbd" on, SABnzbd no longer deletes a finished download's files before Issuarr has filed them. Only failed downloads have their files deleted. ([`b173408`](https://github.com/issuarr/issuarr/commit/b173408))
- [fix] Settings now apply everywhere they say: downloads in a watched client go through the cover check before they're filed, "Add the series of comics nothing on the watchlist wants" also looks up downloads in a watched client that match nothing, a new search or RSS interval takes effect when you save instead of after a restart, and saving the settings page no longer turns off settings it has no switch for (such as auto-update set in config.ini). ([`64c4614`](https://github.com/issuarr/issuarr/commit/64c4614))
- [fix] Grabs your download client no longer has stop waiting in Downloads > Queue. Clearing SABnzbd's history (or removing jobs in NZBGet or your torrent client) used to leave those grabs at "Waiting on client" for good. Issuarr now checks every 10 minutes for the exact jobs it sent. When a job is missing on two checks in a row, Issuarr rechecks that series' folder, and the issue goes back to Wanted unless the file is already there. The Queue has a "Clear grabs the client no longer has" button to do this now, and a Forget button on rows Issuarr can't look up. ([`4b18246`](https://github.com/issuarr/issuarr/commit/4b18246), [`6bd3836`](https://github.com/issuarr/issuarr/commit/6bd3836))
- [fix] Grabs sent to SABnzbd or NZBGet before Issuarr restarts are filed again instead of sitting at "Finished downloading. Waiting to be filed" for good (issue #268). On start, Issuarr picks up its own grabs that are still Snatched and that the client still has. A grab that is still downloading no longer holds up the others, so a finished download is filed even while an earlier one is still coming in. ([`c8cb20c`](https://github.com/issuarr/issuarr/commit/c8cb20c))
- [fix] Forget on the Queue now clears old "Waiting on client" grabs it used to refuse with "That grab isn't waiting any more" (issue #271). A grab whose issue is already Downloaded no longer shows as waiting because of an old one-off record, and Forget on a grab whose series is no longer in your library marks that grab Failed so it leaves the Queue. ([`6a099a9`](https://github.com/issuarr/issuarr/commit/6a099a9))
- [fix] A pack download no longer takes over issues of the pack that another grab already has on the way (for example sent to SABnzbd): they stay with that grab instead of being marked Snatched again by the pack, and a failed pack download no longer marks them Skipped. ([`7a40c7a`](https://github.com/issuarr/issuarr/commit/7a40c7a))
- [fix] History keeps every grab: when an issue is grabbed again from the same indexer, the new grab gets its own line instead of replacing the earlier one, so repeat sends show up. ([`8e040f2`](https://github.com/issuarr/issuarr/commit/8e040f2))
- [fix] A GetComics download no longer fails with "No such file or directory" when the html_cache folder inside the cache folder is missing. The folder is made when it's needed. ([`38dc293`](https://github.com/issuarr/issuarr/commit/38dc293))

### Annuals

- [fix] With "Keep annuals with their series" on, a library scan now finds annual files named for their own annual series, such as "Sonic the Hedgehog Annual 2024 001 (2024)", "Sonic the Hedgehog Annual 2024 #1" or "Sonic the Hedgehog Annual (2024)", and files each one on the right annual even when several annual series all have a #1 (issue #274). ([`ce23b89`](https://github.com/issuarr/issuarr/commit/ce23b89))
- [fix] With "Keep annuals with their series" on, a downloaded annual named for its own annual series (such as "Sonic the Hedgehog Annual 2024 001") is filed as the annual under its series instead of going to Needs attention. In Needs attention such a file is matched to that annual, the issue picker lists the annuals after the issues, and File as works for an annual. The Unmatched page's issue picker and the series page's Match files list the annuals too (issue #274). ([`ef4c960`](https://github.com/issuarr/issuarr/commit/ef4c960))
- [fix] With "Keep annuals with their series" on, Match a file and Match files on the series page now list the annuals too (shown as "Annual 2024 #1"), and each annual's menu has Match a file. A file matched to an annual by hand stays matched through rechecks, the same as an issue (issue #274). ([`e3062b7`](https://github.com/issuarr/issuarr/commit/e3062b7))
- [fix] With "Keep annuals with their series" on, CBL import finds an annual that is already listed under its series. It used to call the annual missing and add its annual series as a separate series (issue #274). ([`3cc9baa`](https://github.com/issuarr/issuarr/commit/3cc9baa))
- [fix] An annual that is listed both under its series and as an issue of a separate "Annual" series (for example after Mass Import adds Fantastic Four Annual) is no longer grabbed twice: once either copy is Snatched or Downloaded, search skips the other. ([`211226b`](https://github.com/issuarr/issuarr/commit/211226b))
- [fix] Files of a series whose own name has "Annual" in it, such as "Thor Annual (1966)", are now read as that series' annuals when Issuarr checks the series' files or files a download. ([`069c0f4`](https://github.com/issuarr/issuarr/commit/069c0f4))

### Covers and matching

- [feat] Before filing an issue, Issuarr compares the file's front cover with the issue's cover on ComicVine, the way ComicTagger's automatic identification does. A clearly different cover goes to Needs attention instead of being filed. Turn on "Issues must match by cover to get filed" (Settings > Post-processing) to hold back anything that isn't a match, and set how close covers must be with "Cover match strictness". On Needs attention each suggestion shows how its cover compares, matching covers come first, and a file is filed on its own when exactly one suggestion's cover clearly matches. Checking costs no ComicVine API requests, only the cover image download. ([`c8a4215`](https://github.com/issuarr/issuarr/commit/c8a4215))
- [feat] When an import finds several ComicVine series that could be the one, it compares the cover of the series' #1 file with issue #1 of each, using one ComicVine request for all of them, and imports the series whose cover clearly matches instead of leaving it under Needs a choice. In the Choose a match window, each series shows whether its cover matches, and a single match moves to the top. ([`16f30be`](https://github.com/issuarr/issuarr/commit/16f30be))
- [fix] In Import results' Choose a match window, the file whose cover is shown first is now #1 (or the lowest whole number after it), the issue ComicVine shows each series by, instead of a #0 or #½ that sorts ahead of it. ([`36e1d9d`](https://github.com/issuarr/issuarr/commit/36e1d9d))
- [fix] Adding the series of comics nothing on the watchlist wants now finds more of them: it reads ComicVine's other names for a series (X-Men '95 is also "X-Men Annual 1995"), finds one-shots and graphic novels with no issue number by their year, and counts the files it couldn't identify instead of skipping them. With it on, Try filing again looks up the series of the files nothing claimed first. ([`36720b1`](https://github.com/issuarr/issuarr/commit/36720b1))

### Needs attention

- [feat] After Try filing again, Needs attention says why the files that are left weren't filed, such as "12 for series not on your watchlist, 2 already in your library", not just how many there are. ([`0042340`](https://github.com/issuarr/issuarr/commit/0042340))
- [feat] On Downloads > Needs attention, series are ranked by the year: a search for "X-Men Annual 2000" lists X-Men Annual by how near each run is to 2000, and two series with the same name and year sit together, each showing when it came out. When nothing on your watchlist has both the name and the issue, the picker searches ComicVine straight away. ([`89e47d2`](https://github.com/issuarr/issuarr/commit/89e47d2))
- [feat] On Downloads > Needs attention, a damaged file in your library shows which issue it is, and Move to trash and mark Wanted sends it to the trash, marks that issue Wanted and looks for a good copy. Plain Move to trash still leaves the issue as it was. ([`aae72e2`](https://github.com/issuarr/issuarr/commit/aae72e2))
- [feat] On Downloads > Needs attention, when the suggested issue is already in your library, the row says so and offers Move to trash instead of filing a second copy. Other suggestions already in your library are marked too. ([`bb71655`](https://github.com/issuarr/issuarr/commit/bb71655))
- [fix] Import results, including Needs a choice, now drop files that are gone when their whole folder was deleted or moved too, such as an emptied _UNMATCHED or publisher folder. Before, those stayed listed as if they still needed a choice. A library folder that isn't mounted is still left alone. ([`aa60230`](https://github.com/issuarr/issuarr/commit/aa60230))

### File names

- [fix] More file names read correctly on import and Recheck: "Saga Vol. 2" with nothing after the volume keeps its whole series name instead of losing a word, "Legend Of Supreme #1 of 3" (and "#1of4") is issue 1 instead of 3, and "Supreme v1 - Glory Days #1" keeps "Glory Days" in the name. ([`4c596ff`](https://github.com/issuarr/issuarr/commit/4c596ff))
- [fix] File names that put the series' year before the volume, such as "30 Days of Night (2011) v03 - Run Alice Run", are now read as volume 3 of that series, so Recheck files them under a TPB, HC or GN series. GN and OGN (graphic novel) in a file name count as a collected edition the same way TPB and HC do, including for AirDC++ pack downloads. A name like "Spider-Man 2099 (2015) v3 001" is now read instead of failing with an error. ([`f788675`](https://github.com/issuarr/issuarr/commit/f788675))
- [fix] A publisher in brackets and "GN" after a title, as in "Silver Surfer Homecoming GN [Marvel] (1991)", are no longer read as part of the series name. ([`4dd3eb2`](https://github.com/issuarr/issuarr/commit/4dd3eb2))
- [fix] A year right after "Annual" in a file name, such as "X-Men Annual 2000" or "X-Men - Dr. Doom Annual (1998)", is read as the year instead of issue #2000. Filing still finds a series named for that year, such as X-Men 2000, and Needs attention no longer shows "#2000" as the issue. ([`0facbbd`](https://github.com/issuarr/issuarr/commit/0facbbd))
- [fix] File names where a tool wrote a character as its UTF-8 bytes, such as "X-Men _C2_BD (1998)" for X-Men ½, are read with the character put back, so the name reads as X-Men #½ instead of a series called "X-Men C2 BD". The file keeps its name. ([`32bb6bc`](https://github.com/issuarr/issuarr/commit/32bb6bc))
- [fix] A reading-order number at the start of a book's name, such as "12 - Aliens Omnibus v03", is dropped from the series name. Names like "52 - Week Fifty-Two" keep their number. ([`8386f3b`](https://github.com/issuarr/issuarr/commit/8386f3b))
- [fix] Books numbered only by volume, such as "Aliens Omnibus v04", are filed with the volume as the issue number when the name has no issue number, and a series that still has Wanted issues is no longer skipped as "100% complete" because of an out-of-date count. That count had left Aliens Omnibus vols 2 to 6 unfiled after JDownloader finished them. After filing a download's folder, Issuarr now removes the folder if it is left empty. ([`39a49ec`](https://github.com/issuarr/issuarr/commit/39a49ec))
- [fix] A year that shares its brackets with other words in a file name, such as "The Star Wars 007 (2015, Marvel edition)", is read as the year again, so Needs attention offers the series from that year instead of a newer one with the same name. When a file name has no year, Needs attention takes it from the pack folder the file came in. ([`a55e415`](https://github.com/issuarr/issuarr/commit/a55e415))
- [fix] Series names with characters that can't go in a file name, such as "Young Avengers: Style > Substance", no longer leave double spaces in folder and file names. That one is now "Young Avengers Style Substance". ([`1200753`](https://github.com/issuarr/issuarr/commit/1200753))

### Searching

- [fix] Searching ComicVine for a name with a dotted acronym, such as "M.O.D.O.K." or "G.I. Joe", finds that series instead of thousands of unrelated ones made of single letters. ([`72cde4d`](https://github.com/issuarr/issuarr/commit/72cde4d))

### Notifications

- [feat] The Grabbed notification now shows the issue's cover (or the series cover for a pack), and Needs attention shows the cover of the first new file. Mattermost now shows covers too, as a link to the ComicVine cover. Its "Notify when an issue is grabbed" switch never sent anything; it does now. Pushover and Telegram only attach a cover when their image switch is on. ([`c5a1af19`](https://github.com/issuarr/issuarr/commit/c5a1af19))
- [feat] The "Files added" notification now shows a cover on Discord and the other services that show covers: the file's own cover when you match it by hand, or the series cover after a recheck or import. ([`bac2672c`](https://github.com/issuarr/issuarr/commit/bac2672c))

### Security, startup and other fixes

- [fix] Indexer API keys, passwords and tokens no longer appear in the log file, the console or the Logs page. Search URLs show `apikey=REDACTED`, and the values of every key, password and token setting are masked wherever they would be written, including in error tracebacks. ([`d712be4`](https://github.com/issuarr/issuarr/commit/d712be4))
- [fix] The care package (About page) now removes API keys, passwords and tokens from its copy of the database too, not just from the logs and settings, and its zip is compressed so it fits under GitHub's attachment limit more often. ([`fcbaa6b`](https://github.com/issuarr/issuarr/commit/fcbaa6b))
- [fix] Issuarr starts again on Python 3.12 and newer when setuptools isn't installed. An old built-in copy of natsort needed it and stopped startup with "natsort is missing". ([`f95accf`](https://github.com/issuarr/issuarr/commit/f95accf))
- [fix] Series descriptions no longer lose their last character when they have no "Collected" section (issue #266). Descriptions that were already cut short come back in full the next time the series is refreshed. ([`0371eb8`](https://github.com/issuarr/issuarr/commit/0371eb8))
- [fix] When Issuarr can't create a folder, for example because of its permissions, it logs a warning instead of crashing (issue #270). ([`2c01316`](https://github.com/issuarr/issuarr/commit/2c01316))

## 0.11.0 (26 October 2026)

### Notifications

- [feat] More notifications to choose from in Settings > Notifications: new files on Needs attention, series on Import results waiting for you to choose a match, a download client that can't be reached, and low disk space on the library, download or config folder (below 10 GB free unless you change it). These are on, checked every five minutes, and each is sent once. You can also be told when scheduled tasks start and finish, and pick which tasks; that is off. ([`1fc92106`](https://github.com/issuarr/issuarr/commit/1fc92106))
- [feat] You can choose which notifications are sent. Settings > Notifications has two new switches for every service: Notify when an issue is downloaded and filed (on, as before) and Notify when files are added by hand (off). Files added by hand covers a file matched on Needs attention, a series imported with its files, and files a recheck finds that you put in a series folder yourself, one message per series such as "Added to Issuarr: Saga (2018) #54, #55". Discord now shows the right series name on filed issues, and the webhook sends these as the event "added". ([`9b16ca2f`](https://github.com/issuarr/issuarr/commit/9b16ca2f))
- [feat] ntfy and a generic JSON webhook join the notification services. ntfy posts to ntfy.sh or your own server, with the cover attached when an issue is filed; the webhook sends the same events to any address as JSON, described in the Notifications guide. ([`1da4c2d`](https://github.com/issuarr/issuarr/commit/1da4c2d))

### Import and library

- [feat] The Library has an Unmatched tab for comic files in your library that no issue points to. Each folder with such files gets a card, and a folder inside a series' folder says which series, so stray files there stand out too. Open a card to see its files with their covers, what each name reads as, the closest series on your watchlist and where it stands on Import results. Ignore hides a file until it changes. The list comes from your last library scan; work folders, story arcs and Grabbag are left out, and nothing is moved. ([`fd390bab`](https://github.com/issuarr/issuarr/commit/fd390bab))
- [feat] Unmatched files can now be matched from their folder page: Match to issue ties one file to the issue you pick, and Match folder to series sends every file in the folder to a series, each tied to the issue its name says. Pick the series from your watchlist or add it from ComicVine. Before anything moves you see how many files go into the series' folder; they keep their names, and nothing is ever moved into a work folder. ([`bdcd4917`](https://github.com/issuarr/issuarr/commit/bdcd4917))
- [feat] A series page now lists "Other files in this folder" under Related issues and TPBs: every comic file in the series' folder that isn't one of its issues. Files another series in the same folder owns link to that series and issue; files no issue points to say what their name reads as and offer Match… or Other series…. A note that a file may belong to another series shows next to that file. The list only appears when there's something to show. ([`b74b926e`](https://github.com/issuarr/issuarr/commit/b74b926e))
- [feat] Import & scan has an "Only new or changed files" switch, on by default, so scanning your library again skips files it already has unless their size or date changed. ([`d0f82a2`](https://github.com/issuarr/issuarr/commit/d0f82a2))
- [fix] A library scan skips folders whose name starts with _ or ., and the duplicates, review and trash folders, so they no longer turn up as series on Import results. ([`120bab2`](https://github.com/issuarr/issuarr/commit/120bab2))
- [fix] A library scan no longer asks ComicVine about tagged files whose issue Issuarr already has. ([`5e29886`](https://github.com/issuarr/issuarr/commit/5e29886))
- [feat] On Import results, Choose match (for series under Needs a choice) opens a window like Needs attention: the cover and names of your files next to each ComicVine series the import found, with its cover, year, publisher, issue count and description, closest first. A warning shows when a series has fewer issues than your files go up to, and a search box finds another series by name or ComicVine link. Using a series imports it and opens the next one that needs a choice. If another import is running, your choice waits under Not imported and is used by Import everything not imported. ([`5e00208`](https://github.com/issuarr/issuarr/commit/5e00208))
- [feat] The Choose match window on Import results shows the folder a series' files are in, since folder names often carry the year or publisher. Hover a file name to see its full path. ([`4f7a75ae`](https://github.com/issuarr/issuarr/commit/4f7a75ae))
- [feat] Choosing a series' match while another import is running no longer leaves it waiting under Not imported. The running import imports it next, before the rest of its list. ([`4f7a75ae`](https://github.com/issuarr/issuarr/commit/4f7a75ae))
- [feat] A series whose files sit under a publisher folder (DC, Marvel, Image, or an imprint like Vertigo) is matched with that publisher in mind. An import no longer picks another publisher's series by itself (for example Panini for a series in a DC folder), so it waits under Needs a choice instead, and the Choose match window lists that publisher's series first, marked "Matches the folder". ([`4f7a75ae`](https://github.com/issuarr/issuarr/commit/4f7a75ae))
- [feat] Import results has a ComicVine column showing each series' ComicVine ID. A series that was imported as the wrong one has a Wrong series… button that opens the series with the Wrong series window, where you find the right series and its files move to it. The Imported tab no longer shows Import buttons. ([`113a8ac`](https://github.com/issuarr/issuarr/commit/113a8ac))
- [feat] On Import results, a series that wasn't matched (or was matched wrongly) has a ComicVine ID button. Paste the series' or one of its issues' ComicVine link, or an ID like 4050-39340, 4000-664333 or just the number, and Issuarr adds that series and imports its files, moving and renaming them like any other match. ([`ff49aeab`](https://github.com/issuarr/issuarr/commit/ff49aeab), [`0983337a`](https://github.com/issuarr/issuarr/commit/0983337a))
- [fix] Import results no longer calls a file Imported when the import tied it to no issue, such as a TPB in a series of single issues or a file in a folder no series owns. Those now say "Imported, no issue" under their own tab, and turn back to Imported once an issue points to them, for example after you match them by hand. The Files button on a row now lists only that row's files. ([`44003b0`](https://github.com/issuarr/issuarr/commit/44003b0))
- [fix] Import results no longer asks you to choose a match for files that were deleted or moved since the scan. Files that are no longer on disk are removed from Import results when you open the page or the series, so they also drop out of the Needs a choice count. If a whole library share is offline, its results are left alone. ([`befd9441`](https://github.com/issuarr/issuarr/commit/befd9441))
- [fix] Series on Import results no longer stay stuck on "Importing". Files a series' import didn't bring in (for example one that couldn't be moved) go back to Not imported with a line in the log, and starting a new import resets series left behind by an import that was cut off. ([`875bb39`](https://github.com/issuarr/issuarr/commit/875bb39))
- [fix] In the Choose match window, files that were .cbr when scanned and have since become .cbz show their cover again, and the import uses the new name. A file listed more than once shows once, and one that's no longer on disk is marked missing. ([`86843b3`](https://github.com/issuarr/issuarr/commit/86843b3))
- [fix] The Files column on Import results shows each series' number of files again instead of "None". ([`f06837c`](https://github.com/issuarr/issuarr/commit/f06837c))
- [fix] Import & scan with Read metadata on no longer drops .cbz files that have no tags inside. They were found and parsed, then left out, so the scan said it was importing 0 files and Import results stayed empty. They are now matched by their file name like any other untagged file. ([`d3e75c0d`](https://github.com/issuarr/issuarr/commit/d3e75c0d))
- [fix] Library > Update all now refreshes every active series from ComicVine. It used to skip every series refreshed in the last 7 days without saying so, which on a newly imported library meant it did nothing. A series with a corrected series year no longer stops a refresh partway. ([`b4da113c`](https://github.com/issuarr/issuarr/commit/b4da113c))
- [feat] Files moved into your library by Import & scan now get the same treatment as downloads: a .cbr becomes a .cbz when CBR to CBZ (or metadata tagging) is on, and WebP on import converts them if it's on. ([`3cebfd60`](https://github.com/issuarr/issuarr/commit/3cebfd60))
- [feat] With tagging on, importing a series now also tags its files that have no ComicInfo.xml, from the series and issue details Issuarr already has, so it doesn't wait on ComicVine. A .cbr is made a .cbz first. Before, only downloaded issues got tags, so readers like Kavita showed the imported issues as a separate series. ([`54364e0e`](https://github.com/issuarr/issuarr/commit/54364e0e), [`7391c332`](https://github.com/issuarr/issuarr/commit/7391c332))
- [fix] The Import results page loads much faster after a big scan. It used to count each series' files with separate lookups. ([`bbe35918`](https://github.com/issuarr/issuarr/commit/bbe35918))
- [fix] Scanning the same folder again in Import & scan replaces its import results instead of listing every file again, so file counts no longer double with each scan. The next scan also clears copies left by earlier scans. ([`b7301db7`](https://github.com/issuarr/issuarr/commit/b7301db7))
- [fix] Import & scan no longer fails a whole series when one file's issue number isn't in the series (such as a collected edition). That file is moved under its own name and the rest carry on. ([`365b9ee3`](https://github.com/issuarr/issuarr/commit/365b9ee3))
- [feat] Find > Discover lists new #1s from the last few weeks, the same from the publishers you collect most, and every series with a recent issue, all from the weekly pull lists Issuarr already keeps. Series you have are marked, and the rest can be added in one click. ([`2bd033a`](https://github.com/issuarr/issuarr/commit/2bd033a))
- [feat] CBL import can pick a reading list straight from the community CBL-ReadingLists collection, without downloading a .cbl file first. ([`ab2f8de`](https://github.com/issuarr/issuarr/commit/ab2f8de))

### Matching and ComicVine

- [fix] Filing places files like "Uncanny X-Men Annual 1999" in the series of that name. The year was read as issue #1999, so Try filing again left them in Needs attention even when Uncanny X-Men 1999 (which ComicVine also calls Uncanny X-Men Annual 1999) was on your watchlist. When exactly one watchlist series has the name with the year, or has it as another name, the file is filed as that series' only issue, or #1. ([`702df6f5`](https://github.com/issuarr/issuarr/commit/702df6f5))
- [feat] On Needs attention, opening Choose the issue for a file that no series on your watchlist matches now searches ComicVine straight away, so the likely series is listed without clicking Search ComicVine. It searches once when you open it, never in the background. ([`5adcdb52`](https://github.com/issuarr/issuarr/commit/5adcdb52))
- [fix] Removing a series together with its files no longer deletes a folder that another series also uses, or that holds comic files which aren't that series' issues. The series is still removed, the folder stays, and the log says why. ([`5b19a124`](https://github.com/issuarr/issuarr/commit/5b19a124))
- [fix] Needs attention no longer offers a yearly annual as another year's. Uncanny X-Men Annual 1995, 1997 and 1998 were all offered Uncanny X-Men 1999 with its one issue picked, because the names differ by a single digit. A series whose name carries a different year is no longer suggested, and a one-shot's only issue is picked only when its name really matches the file's. ([`5c2485ce`](https://github.com/issuarr/issuarr/commit/5c2485ce))
- [fix] Series that share a folder, like Avengers (1963) and Avengers (1998), no longer take each other's files. A recheck used to match a file by name and issue number alone and keep the larger file, so Avengers (1998) listed 83 issues as owned with 1963 files while its own files sat unmatched. In a folder shared with another series, a file whose year is 3 or more years from the issue's cover date is no longer matched to it, and when two files fit one issue the one from the issue's own year wins before the size rule. Issues that only had the wrong volume's file go back to Wanted after the next recheck. ([`88fcb019`](https://github.com/issuarr/issuarr/commit/88fcb019))
- [fix] Recheck files marks a Downloaded issue whose file is gone as Skipped instead of Archived, so it counts as missing rather than owned. Issues already Archived are left alone. ([`38c39c0`](https://github.com/issuarr/issuarr/commit/38c39c0))
- [feat] A series page warns about files in its folder that probably belong elsewhere: another volume numbered well past the series' last issue, or a TPB, HC or Omnibus in a series of single issues. Review shows them with covers, and Move to Needs attention takes one out to be filed in the right series. ([`3707896`](https://github.com/issuarr/issuarr/commit/3707896))
- [feat] Wrong series asks its questions first and then finishes on its own, so you can close the window while the right series loads. The wrong series is only removed when every file moved, and its folder is never deleted. ([`1a302dc`](https://github.com/issuarr/issuarr/commit/1a302dc))
- [fix] Search ComicVine on Needs attention (and in Wrong series and Choose match) finds series the old search missed. It now uses ComicVine's own best-match search, the one comicvine.gamespot.com uses, which also reads each series' other names: "X-Men Annual 1995" finds X-Men '95, which ComicVine also lists as X-Men Annual 1995, and the list says which name matched. A year in brackets, like "Silver Surfer Dangerous Artifacts (1996)", puts series from that year first. Only comic series are searched, never the TV shows ComicVine also calls series. The watchlist suggestions read those other names too, and a one-shot is offered with its only issue already picked. ([`a32ac71d`](https://github.com/issuarr/issuarr/commit/a32ac71d))
- [fix] Search ComicVine shows each series' publisher again instead of "Unknown", and lists up to 20 series instead of 10. ComicVine's best-match search leaves publishers out, so Issuarr now asks for them in one extra ComicVine call; that also makes the ignored publishers setting apply to these results. ([`7af976d7`](https://github.com/issuarr/issuarr/commit/7af976d7))
- [fix] Searching ComicVine from Add series, or from the search box on the results page, now shows a large spinner in the middle of the screen with a "please wait" message until ComicVine answers, instead of only the browser tab spinning. If the search fails or there's no ComicVine API key, the results page says so instead of staying blank, and a search with no results no longer makes a second, pointless ComicVine request. ([`1ed43491`](https://github.com/issuarr/issuarr/commit/1ed43491))
- [feat] Paste a ComicVine series or issue link (or 4050-… / 4000-… ID) into Add series, Wrong series, the Needs attention series picker or Match files to find exactly that series, and that issue where one is being picked. ([`21c49f2`](https://github.com/issuarr/issuarr/commit/21c49f2))
- [feat] Add series results open in a "Best match" order: the closest name first, then a year you typed, publishers you already collect, and longer, newer runs. ([`69a2645`](https://github.com/issuarr/issuarr/commit/69a2645))
- [fix] Every ComicVine request, tagging included, now waits its turn on one shared schedule, so a scan, tagging and a refresh running together stay within your ComicVine pacing instead of getting Issuarr blocked. Settings > ComicVine shows the current wait. ([`72b1bf5`](https://github.com/issuarr/issuarr/commit/72b1bf5))
- [feat] The log says what each ComicVine series search was for, the words sent and how many results came back, so an empty search can be traced. ([`6c54faf`](https://github.com/issuarr/issuarr/commit/6c54faf))

### Files, tagging and Library check

- [feat] Tools > Library check opens every comic in your library and lists the ones that are damaged, aren't comics, have no pages, or hold another .cbz/.cbr instead of pages. Wrapped files can be unwrapped in place, and damaged ones sent to the trash and downloaded again. ([`a5bfa3e`](https://github.com/issuarr/issuarr/commit/a5bfa3e))
- [feat] Tools > Duplicates finds issues you have more than one file of and keeps the best copy (one that opens, then tagged, then more pages, then larger). The others go to the duplicate folder if one is set, or to the trash. ([`5862221`](https://github.com/issuarr/issuarr/commit/5862221))
- [feat] Library check now lists solid RARs, which read fine but which some readers, Kavita among them, can't open. Repack to .cbz makes each one a .cbz with the same pages and keeps the original in the trash. ([`e2caf676`](https://github.com/issuarr/issuarr/commit/e2caf676))
- [fix] Old .cbr files that unrar complains about as a whole, even though every page reads, are no longer called damaged. WebP conversion and tagging now repack them to .cbz, checking each page against its own checksum, so a file that's really broken is still left alone. ([`235cda61`](https://github.com/issuarr/issuarr/commit/235cda61))
- [feat] A series' ⋯ menu has Check files, which reads every file of just that series through to find damaged files, files that aren't comics or files that wrap another comic, without waiting for a whole-library check. When a file needs a look it opens Tools › Library check, where you choose what to do with it. ([`546d446f`](https://github.com/issuarr/issuarr/commit/546d446f))
- [fix] Library check no longer re-reads files that WebP conversion has already read through and that haven't changed since, and files WebP found damaged show up in its list straight away. On a library WebP has mostly converted, the first check opens far fewer files. The page also warns that a first check of a large library can take hours and is meant for when you suspect damaged files, and asks before starting one. ([`cca91f14`](https://github.com/issuarr/issuarr/commit/cca91f14))
- [fix] Library check no longer stops at the first .cbr file. It stopped there while still saying every file checked out, so most of the library went unchecked. A file it can't read is now listed as unchecked instead of ending the run, and if a run does stop, the page says how far it got and why. ([`310f512d`](https://github.com/issuarr/issuarr/commit/310f512d))
- [feat] With "Write metadata into files" on, files already in your library that have no ComicInfo.xml now get one on their own: Issuarr looks for them 10 minutes after it starts and then once an hour, and writes tags from the series and issue details it already has, without asking ComicVine. Only each file's list of contents is read, the tags are added to the end of the file instead of rewriting it, and files that haven't changed aren't opened again. This replaces the Tag untagged files button on Library check, which is back to finding damaged files only. ([`23675d8a`](https://github.com/issuarr/issuarr/commit/23675d8a))
- [fix] Tags written from Issuarr's stored details (by Library check's Tag untagged files, WebP conversion and imports) now include each issue's summary. Refreshing a series already downloaded the descriptions from ComicVine and then dropped them; now they're kept, so this costs no extra ComicVine requests. Series pick up their summaries on their next refresh. ([`5054b84e`](https://github.com/issuarr/issuarr/commit/5054b84e))
- [feat] With tagging on, WebP conversion now adds a ComicInfo.xml to any file it converts that has none, using the series and issue details Issuarr already has (series, issue number, issue count, volume, cover date, publisher and the ComicVine issue ID). It doesn't ask ComicVine, so a nightly run isn't slowed down, and the values match what tagging writes so readers like Kavita list these files with the rest of the series. Files that already have tags aren't changed. ([`213ec135`](https://github.com/issuarr/issuarr/commit/213ec135))
- [feat] The WebP library run and the nightly run now take .cbr files too: each is repacked to .cbz, checked page by page, before its pages are converted. ([`4fa6d65`](https://github.com/issuarr/issuarr/commit/4fa6d65))
- [fix] Repacking a large .cbr is far faster (about 3 seconds instead of over a minute for a 180 MB file), so the largest files no longer hold up WebP runs for an hour. ([`2af78c9`](https://github.com/issuarr/issuarr/commit/2af78c9))
- [fix] Adding tags to a file that already has a ComicInfo.xml never adds a second one. ([`b090ad9`](https://github.com/issuarr/issuarr/commit/b090ad9))

### Searching and downloads

- [feat] Stop and pause buttons: a running Auto-Search, RSS Feeds or Folder Monitor task can be stopped from Tasks, Wanted can pause or stop searching, and Downloads can pause direct downloads or stop them all. Issues stay Wanted, and a restart resumes everything. ([`5df526e`](https://github.com/issuarr/issuarr/commit/5df526e))
- [feat] Settings > Search providers can load indexers from Prowlarr: tick the ones you want and they are added as Newznab or Torznab indexers. With Keep in sync on, Issuarr picks up changes in Prowlarr every 6 hours. ([`0838fec`](https://github.com/issuarr/issuarr/commit/0838fec))
- [feat] The RSS check now reads your Torznab indexers' newest releases as well as Newznab's, so torrent indexers can catch new issues without a search per issue. ([`e23124a`](https://github.com/issuarr/issuarr/commit/e23124a), [`f56d5d7`](https://github.com/issuarr/issuarr/commit/f56d5d7))
- [feat] A release that failed before isn't grabbed again when it comes back under a new id or from another indexer; its name is compared too. ([`87276a4`](https://github.com/issuarr/issuarr/commit/87276a4))
- [feat] Search results under 1 MB are always skipped as fakes, even with Minimum file size off. ([`185e081`](https://github.com/issuarr/issuarr/commit/185e081))
- [fix] A search provider that keeps failing is skipped again. It was blocked under one name and looked up under another, so GetComics and indexers were never actually skipped. ([`1b93b86`](https://github.com/issuarr/issuarr/commit/1b93b86))
- [fix] Deleting a series while one of its issues is being searched stops that search, and bulk delete, a series ComicVine removed and the API's delComic take its issues out of the search queue too. Downloads > Queue links the series being searched, and Wanted no longer shows the flow line. ([`233c648`](https://github.com/issuarr/issuarr/commit/233c648), [`a826cb0`](https://github.com/issuarr/issuarr/commit/a826cb0))
- [fix] A GetComics post's links to other posts are no longer taken for downloads (one sent JD2 crawling a whole run of Hulk packs). Another post the page links to is tried only after all of the post's own links have failed. ([`a9ab552`](https://github.com/issuarr/issuarr/commit/a9ab552))
- [fix] PixelDrain album links download again; the largest comic in the album is taken. ([`5a11f89`](https://github.com/issuarr/issuarr/commit/5a11f89))
- [fix] **Allow pack downloads** in a series' settings works now. It only showed with 32P turned on and search ignored it, so GetComics packs were used for every series. It now shows on every series and is on by default; turn it off and search won't grab GetComics packs for that series. ([`2c75bc36`](https://github.com/issuarr/issuarr/commit/2c75bc36))
- [fix] Marking issues Wanted from the Ledger or a series page now also searches for picked issues that were already Wanted, instead of skipping them. ([`d66cacc`](https://github.com/issuarr/issuarr/commit/d66cacc))
- [fix] JDownloader 2 has a new optional "Same folder, as Issuarr sees it" setting for when JD2 and Issuarr see the download folder under different paths (such as /output and /downloads). Without it, those downloads were never filed and stayed in the folder. ([`f3416b9`](https://github.com/issuarr/issuarr/commit/f3416b9), [`b984b35`](https://github.com/issuarr/issuarr/commit/b984b35))
- [fix] JDownloader 2 downloads are watched across every mirror sent, so Issuarr no longer gives up and downloads an issue again while another mirror is still going or has already finished. Packages JD2 saves in dated subfolders are filed, and empty folders from unused mirrors are removed. ([`ec2a02f`](https://github.com/issuarr/issuarr/commit/ec2a02f), [`47d47a6`](https://github.com/issuarr/issuarr/commit/47d47a6))
- [feat] Downloads you add to JDownloader 2 yourself with the comment "issuarr" are filed against your watchlist once they finish, and taken off JD2's list. Issuarr's own JD2 downloads carry that comment too. ([`df27025`](https://github.com/issuarr/issuarr/commit/df27025))
- [fix] When JDownloader 2 downloaded the same issue from more than one mirror, the extra copies, unfinished .part files and the zip JD2 unpacked stayed in its download folder after the issue was filed. Issuarr now moves them to the Needs attention trash once the issue is in your library, and removes the emptied folders. Only that download's own files are touched. ([`1a6c59e8`](https://github.com/issuarr/issuarr/commit/1a6c59e8))
- [fix] With JDownloader 2 turned on but no JDownloader 2 address set, the JD2 queue no longer crashes over and over. It logs a warning that the address is missing, and Restart queue hands downloads that were waiting on JD2 to the built-in downloader. ([`c7155591`](https://github.com/issuarr/issuarr/commit/c7155591))
- [fix] A built-in download that fails its check, or a .zip that won't unpack, is deleted instead of left in the download folder, and filing or trashing a file from Needs attention clears its emptied folder. ([`70a1bb2`](https://github.com/issuarr/issuarr/commit/70a1bb2))
- [feat] AirDC++ can grab a series' other Wanted issues from the same peer folder an issue just came from. Off by default, in Settings > AirDC++. ([`6a50066`](https://github.com/issuarr/issuarr/commit/6a50066))
- [fix] A SABnzbd address that doesn't answer no longer keeps the web page from opening for minutes after a restart. The SABnzbd check at startup now runs in the background, gives up after 30 seconds, and only retries without SSL checks when the problem was the certificate. Test SABnzbd in Settings gives up after 30 seconds too. ([`ce5a8d8a`](https://github.com/issuarr/issuarr/commit/ce5a8d8a))

### Screens

- [feat] After an update, a What's new window lists what changed since you last saw it, with a link to each change on GitHub. It shows once; closing it marks those changes as seen. ([`949ab99`](https://github.com/issuarr/issuarr/commit/949ab99))
- [feat] A ? button next to the notifications bell (or the ? key) explains the page you're on, lists the keyboard shortcuts, and links to the docs and troubleshooting. ([`28d8d0a`](https://github.com/issuarr/issuarr/commit/28d8d0a))
- [feat] Right-click a series in the Library (or long-press it on a phone) for its actions: open, search for missing issues, refresh, recheck files, pause or resume, select and remove. ([`06ebc71`](https://github.com/issuarr/issuarr/commit/06ebc71))
- [feat] When the Library is sorted by title, an A–Z rail on the right jumps to a letter. On a phone you can slide along it. ([`deb9d67`](https://github.com/issuarr/issuarr/commit/deb9d67))
- [feat] The Library remembers your tab, filter, publisher and sort in the page address, so Back, a refresh or a bookmark brings you to the same view, scrolled to where you were. ([`90d2858`](https://github.com/issuarr/issuarr/commit/90d2858))
- [feat] Messages now pop up as a stack in the bottom corner. Errors stay on screen longer, and hovering a message keeps it open. ([`25044d9`](https://github.com/issuarr/issuarr/commit/25044d9))
- [feat] When Issuarr stops answering (a restart, or the server going away), a bar says so, and a message tells you when it's answering again. ([`e4bfd59`](https://github.com/issuarr/issuarr/commit/e4bfd59))
- [feat] "Are you sure?" questions now open in Issuarr's own window instead of the browser's pop-up, with a button that says what will happen (Remove, Restart, Clear log…). For risky actions, Cancel is selected first. ([`da4d4ad`](https://github.com/issuarr/issuarr/commit/da4d4ad))
- [feat] Wanted can be grouped by series: one line per series with how many issues it's missing, a checkbox for all of them and a button to search them. Shift-click a checkbox to pick every row between it and the last one you clicked. ([`2d7bcf6`](https://github.com/issuarr/issuarr/commit/2d7bcf6))
- [feat] A series' ⋯ menu has "Want from issue…": issues from that number on are Wanted and earlier ones Skipped, also for issues ComicVine adds later. Issues you have, snatched, archived or ignored are left alone. ([`d845252`](https://github.com/issuarr/issuarr/commit/d845252))
- [feat] On a series page, selecting issues or annuals shows a bar with how many are picked and a button for each status (Mark wanted, Skip, Mark archived, Ignore), Write metadata and Clear selection, instead of the old drop-down. The issue list shows 50 issues per page by default instead of 25. ([`58cb0644`](https://github.com/issuarr/issuarr/commit/58cb0644))
- [feat] On a series page, Issue details opens a new window with the cover, credits, summary and file name. The arrows (or the left and right keys) step to the previous and next issue without closing it, and clicking an issue's name opens it too. ([`d99df4e5`](https://github.com/issuarr/issuarr/commit/d99df4e5))
- [feat] The sidebar's Wanted number is now how many issues the Wanted page lists. The number of issues waiting in the search queue, which used to sit there, is now next to Downloads. Tools › Import results shows how many series need you to choose their ComicVine match and opens straight to that list, and the import panel's "Manual" count is now called "Needs a choice" and links there too. ([`283459e`](https://github.com/issuarr/issuarr/commit/283459e))
- [fix] The Ledger no longer says "Mylar" in its labels and messages. ([`8914072`](https://github.com/issuarr/issuarr/commit/8914072))
- [feat] In Settings, a dot next to a section in the sidebar shows which sections have changes you haven't saved yet. ([`fbfb054`](https://github.com/issuarr/issuarr/commit/fbfb054))
- [fix] Settings no longer makes the browser offer to save download client, notification and other service passwords. Issuarr's own sign-in user name and password still can be saved, and the login page fills them in. ([`eb05a33`](https://github.com/issuarr/issuarr/commit/eb05a33), [`9d4e637`](https://github.com/issuarr/issuarr/commit/9d4e637))
- [fix] Settings groups stack in their own columns on wide screens, so a short group no longer leaves an empty gap beside it, and Appearance is last in the sidebar's Settings menu. ([`f63ea95`](https://github.com/issuarr/issuarr/commit/f63ea95))
- [feat] Settings has one "Search Torznab indexers" switch in place of the old torrent search switches, and torrent links in GetComics posts only need Use torrents and a torrent client. ([`ab05f63`](https://github.com/issuarr/issuarr/commit/ab05f63))
- [feat] JDownloader 2 settings moved to their own section on Download clients, and the switch is now "Send mirror links to JDownloader 2". ([`bf1decb`](https://github.com/issuarr/issuarr/commit/bf1decb))

### Project

- [feat] The contributing guide now says plainly that all pull requests are welcome, including AI-written code, as long as the PR says whether it was fully written by AI or AI-assisted and which AI model was used, and that code comments should be few and short. New pull requests have a section to fill this in. ([`ece91af8`](https://github.com/issuarr/issuarr/commit/ece91af8))
- [feat] The Unraid template's support link points to the Issuarr support thread on the Unraid forum. ([`653ccad`](https://github.com/issuarr/issuarr/commit/653ccad))

## 0.10.0 (22 October 2026)

### Trades

- Library > Trades has a "Replaces a whole series" filter for trades you own that together collect every issue of a single-issue series. Selecting them offers to remove that series, and the line names the other trades it takes. ([`305ece6`](https://github.com/issuarr/issuarr/commit/305ece6), [`5eaf14d`](https://github.com/issuarr/issuarr/commit/5eaf14d))
- Series pages have a Related issues and TPBs section listing the trades that collect the series' issues. A trade's page lists the series it collects, with each one's issues and how many of them you have. ([`8af4b77`](https://github.com/issuarr/issuarr/commit/8af4b77), [`995fb3d`](https://github.com/issuarr/issuarr/commit/995fb3d), [`fb3de9c`](https://github.com/issuarr/issuarr/commit/fb3de9c), [`4c3a62e`](https://github.com/issuarr/issuarr/commit/4c3a62e))

### Searching and downloads

- GetComics posts that list volumes as bullets with a subtitle or an issue range ("Batwoman Vol. 5 - Webs (2014)") give links again. ([`aaf6b7a`](https://github.com/issuarr/issuarr/commit/aaf6b7a))
- A GetComics post that only has HD-Digital links no longer crashes the download. ([`7c82419`](https://github.com/issuarr/issuarr/commit/7c82419))
- A post up to a week before ComicVine's store date is accepted, since store dates are often a few days off. ([`207f74d`](https://github.com/issuarr/issuarr/commit/207f74d))
- A TPB, HC or GN result's "Vol. N" no longer stands in for the year, so the wrong volume of trades isn't downloaded over and over. ([`94c61fe`](https://github.com/issuarr/issuarr/commit/94c61fe))
- JDownloader 2 packs finish only when one host has all their files, and filing uses the folder JD2 saved to. ([`cfc7d31`](https://github.com/issuarr/issuarr/commit/cfc7d31))
- Deleting a series removes its issues from the search queue. ([`786b46b`](https://github.com/issuarr/issuarr/commit/786b46b))

### Screens

- The sidebar's service status shows the download clients that are turned on, each with an up or down mark. ([`3d67a31`](https://github.com/issuarr/issuarr/commit/3d67a31))
- The sidebar footer links to the GitHub repository. ([`41eb23d`](https://github.com/issuarr/issuarr/commit/41eb23d))
- The ⋯ menu stays fully visible on series with only one or two issues. ([`d35dcbf`](https://github.com/issuarr/issuarr/commit/d35dcbf))
- "As ComicVine lists it" under Treat this series as clears an earlier choice instead of bringing it back. ([`ecaa7c8`](https://github.com/issuarr/issuarr/commit/ecaa7c8))

## 0.9.0 (20 October 2026)

### Matching and tagging

- ComicTagger is upgraded from the bundled 1.3.5 to 1.6, installed as a package. Running Issuarr without Docker now needs Python 3.10 or newer. ([`52173b6`](https://github.com/issuarr/issuarr/commit/52173b6))
- Tagging stays under ComicVine's hourly limit and waits out a back-off instead of failing files, and tags now include the imprint. ([`d19bd20`](https://github.com/issuarr/issuarr/commit/d19bd20))
- The series menu has "Match files…" and each issue has "Match a file…", to say which file is which issue by hand, with the file's cover beside ComicVine's and a search box. Recheck files also reads the ComicVine issue id that tagging writes into a file. ([`5f64d3f`](https://github.com/issuarr/issuarr/commit/5f64d3f), [`fac0d3f`](https://github.com/issuarr/issuarr/commit/fac0d3f))
- "Wrong series…" in the series menu moves a series' files to the right ComicVine series and rechecks both. ([`093c588`](https://github.com/issuarr/issuarr/commit/093c588))
- A series' details (publisher, imprint, year, volume, edition, age rating, description) can be edited in place on its Details tab, including empty ones. ([`4304957`](https://github.com/issuarr/issuarr/commit/4304957))
- Trades and hardcovers (TPB, HC, GN, Omnibus and similar) are kept out of single-issue series, and a TPB series takes any collected edition in search results. ([`139a9a3`](https://github.com/issuarr/issuarr/commit/139a9a3), [`acedc3a`](https://github.com/issuarr/issuarr/commit/acedc3a))
- "versus" and "vs." count as the same word when matching names, and "Accept any edition in search results" says what it does. ([`acedc3a`](https://github.com/issuarr/issuarr/commit/acedc3a))

### Searching and downloads

- A pack is only grabbed when its years fit the series, and the same pack isn't grabbed twice. ([`2cfaab9`](https://github.com/issuarr/issuarr/commit/2cfaab9))
- Snatched clears once nothing is downloading the issue, and "NNN ctc" file names are read. ([`9e0bda1`](https://github.com/issuarr/issuarr/commit/9e0bda1))
- AirDC++ can choose its own download folder (Settings > Search providers > AirDC++), and the found file's folder is kept exactly. ([`086b8cd`](https://github.com/issuarr/issuarr/commit/086b8cd), [`56fde75`](https://github.com/issuarr/issuarr/commit/56fde75))
- The sidebar's Downloads, Queue and Wanted counts include queued and running downloads and the search queue. ([`24b21b5`](https://github.com/issuarr/issuarr/commit/24b21b5))

### Filing and Needs attention

- Needs attention has a By folder view that acts on a whole collection at once. ([`56732c0`](https://github.com/issuarr/issuarr/commit/56732c0))
- Files you already own say so ("You already have this issue") and get an Already have tab, instead of "couldn't tell which series". ([`0422305`](https://github.com/issuarr/issuarr/commit/0422305))
- The issue picker can search ComicVine and add the series there and then. ([`8833fbb`](https://github.com/issuarr/issuarr/commit/8833fbb))
- What's left over after a pack is filed goes to the Needs attention trash. ([`ad35423`](https://github.com/issuarr/issuarr/commit/ad35423))
- Running now shows how far a filing run has got. ([`7cb7e60`](https://github.com/issuarr/issuarr/commit/7cb7e60))

### WebP conversion

- Converting a large comic streams its pages instead of loading the whole comic into memory. ([`511bdb7`](https://github.com/issuarr/issuarr/commit/511bdb7))

### Ledger and screens

- Series can be removed from Ledger > By series, by ticking them and using the selection bar. ([`ef7708b`](https://github.com/issuarr/issuarr/commit/ef7708b), [`e23db27`](https://github.com/issuarr/issuarr/commit/e23db27))
- The Ledger's totals bar follows the tiles and filters and counts complete series. ([`153c54b`](https://github.com/issuarr/issuarr/commit/153c54b))
- Every list table sorts by clicking its column headers, the way each column reads. ([`223300d`](https://github.com/issuarr/issuarr/commit/223300d), [`dfa078f`](https://github.com/issuarr/issuarr/commit/dfa078f), [`ebbdba1`](https://github.com/issuarr/issuarr/commit/ebbdba1))
- "More" menus open upward when they would be cut off, and Service status fits inside the sidebar. ([`226b634`](https://github.com/issuarr/issuarr/commit/226b634), [`025ae5a`](https://github.com/issuarr/issuarr/commit/025ae5a))

## 0.8.3 (12 October 2026)

### Searching

- Searches keep going while a folder of files waits its turn to be filed (like Needs attention's Try filing again queued behind File as choices), except for the series in that folder. ([`71fc5d1`](https://github.com/issuarr/issuarr/commit/71fc5d1))

## 0.8.2 (12 October 2026)

### Searching

- Searching GetComics reuses results from the last 3 hours, stops reading single-issue results after 3 pages, and no longer waits after an issue's last search, so Wanted searches finish sooner. ([`845828f`](https://github.com/issuarr/issuarr/commit/845828f))
- Searches no longer all wait while a folder of files is being filed, only searches for the series in that folder. ([`03b01bc`](https://github.com/issuarr/issuarr/commit/03b01bc))

### Filing and Needs attention

- Packs grabbed for one series (say, its Annual) now file the other issues they contain too, instead of leaving them in Needs attention. ([`5a45280`](https://github.com/issuarr/issuarr/commit/5a45280))
- Filing accepts a filename year anywhere from the year a series began to a year after the issue came out, so pack issues labelled with the series' start year are filed. ([`8a02e55`](https://github.com/issuarr/issuarr/commit/8a02e55))
- Needs attention has a "Try filing again" button that runs filing over every listed file in the background, and does so by itself once after each update. Choices made with "File as" survive a restart, and every button answers straight away. ([`f1fdfbe`](https://github.com/issuarr/issuarr/commit/f1fdfbe))
- "File as" no longer fails with "__init__() should return None" while a download is being filed. ([`ffa8e6b`](https://github.com/issuarr/issuarr/commit/ffa8e6b))
- Needs attention shows each file's full folder with a Copy path button, its covers keep loading, and the page says it can be slow while downloads run. ([`63ee92a`](https://github.com/issuarr/issuarr/commit/63ee92a), [`f7d0963`](https://github.com/issuarr/issuarr/commit/f7d0963))
- Cover galleries ("007 03 of 03 covers") are read as the issue, not the cover count. ([`c43eb46`](https://github.com/issuarr/issuarr/commit/c43eb46))

### WebP conversion

- The library can be converted to WebP gradually: a set number of files each night in a time window, largest first. Damaged files go to Needs attention. ([`e01046a`](https://github.com/issuarr/issuarr/commit/e01046a), [`b3f250c`](https://github.com/issuarr/issuarr/commit/b3f250c), [`c39edf2`](https://github.com/issuarr/issuarr/commit/c39edf2))
- Conversion choices are remembered, start from modest defaults (2 threads, 1 file at a time), and quality, threads or keeping the originals can change without a new preview. ([`52748e2`](https://github.com/issuarr/issuarr/commit/52748e2), [`a8ffc4f`](https://github.com/issuarr/issuarr/commit/a8ffc4f))

### Ledger

- The Ledger shows whole-library totals above the missing-issues bar, its legend reads Have and Missing, not marked Wanted, and the Missing column sorts by total missing. ([`087a485`](https://github.com/issuarr/issuarr/commit/087a485))

## 0.8.1 (12 October 2026)

The first release: Issuarr is in Unraid Community Applications. It's still beta, below 1.0.

### Searching

- Searching is much faster: GetComics no longer sends the same search twice, stops reading result pages once they stop naming the series (at most 10 pages), and skips "None" searches for issues with no number. ([`906331f`](https://github.com/issuarr/issuarr/commit/906331f), [`12000ae`](https://github.com/issuarr/issuarr/commit/12000ae), [`a13311e`](https://github.com/issuarr/issuarr/commit/a13311e))
- The wait between GetComics search pages is a setting under Search providers > GetComics (3 to 60 seconds, 15 by default). ([`d149695`](https://github.com/issuarr/issuarr/commit/d149695))
- A search waits only while the same issue is being filed, not the whole series; packs still hold their series so nothing downloads twice. ([`e973a28`](https://github.com/issuarr/issuarr/commit/e973a28), [`aba8857`](https://github.com/issuarr/issuarr/commit/aba8857), [`c758d34`](https://github.com/issuarr/issuarr/commit/c758d34))
- Searches show what's being searched, Tier 1 searches are no longer dropped, and new releases wait for release day. ([`83fc80e`](https://github.com/issuarr/issuarr/commit/83fc80e), [`3dc3bcf`](https://github.com/issuarr/issuarr/commit/3dc3bcf))
- GetComics posts that add words inside the series name are matched. ([`dfb61c9`](https://github.com/issuarr/issuarr/commit/dfb61c9))
- The Internet Archive (archive.org) is a direct-download source, set in the download sources list as its own group; its torrents rank with the torrent group. ([`1fe01fd`](https://github.com/issuarr/issuarr/commit/1fe01fd), [`f4cb176`](https://github.com/issuarr/issuarr/commit/f4cb176))

### Downloads

- Download sources are four groups you can order and switch off: GetComics direct, cloud shares, torrent or magnet links (including GetComics posts' torrents), and the Internet Archive. ([`cc77073`](https://github.com/issuarr/issuarr/commit/cc77073), [`1585739`](https://github.com/issuarr/issuarr/commit/1585739), [`d6bebdf`](https://github.com/issuarr/issuarr/commit/d6bebdf))
- Downloaders and JDownloader 2 get the file host's address instead of the GetComics button, so JD2 no longer saves a web page instead of the comic. ([`5159a61`](https://github.com/issuarr/issuarr/commit/5159a61))
- The queue says who is downloading ("Issuarr · Mega", "JDownloader 2 · Mega or another mirror"). ([`203f965`](https://github.com/issuarr/issuarr/commit/203f965))
- "Finished" means filed: the queue shows Waiting to file, Filing, Finished, or Not filed with a pointer to Needs attention. ([`472a98b`](https://github.com/issuarr/issuarr/commit/472a98b), [`bbdd17a`](https://github.com/issuarr/issuarr/commit/bbdd17a))
- Clear finished and Clear failed buttons tidy the queue in one go; downloads still stopping are kept. ([`ff679ba`](https://github.com/issuarr/issuarr/commit/ff679ba), [`1a4928d`](https://github.com/issuarr/issuarr/commit/1a4928d))
- JDownloader 2 jobs that can never finish (expired file-host links, removed items, no progress for 6 hours) are let go and fail over instead of being watched forever; removing a JD2 download sticks. ([`eef9e27`](https://github.com/issuarr/issuarr/commit/eef9e27), [`5caed2e`](https://github.com/issuarr/issuarr/commit/5caed2e))
- The "downloads look stalled" notice ignores downloads JD2 is handling, and Restart queue clears what it counts. ([`9950f49`](https://github.com/issuarr/issuarr/commit/9950f49), [`5aef6bb`](https://github.com/issuarr/issuarr/commit/5aef6bb))
- Clicking Restart twice downloads an item once. ([`e6d1d84`](https://github.com/issuarr/issuarr/commit/e6d1d84))
- After a restart, finished downloads that were never filed are filed again, including partly filed packs. ([`f1b2600`](https://github.com/issuarr/issuarr/commit/f1b2600), [`316bf91`](https://github.com/issuarr/issuarr/commit/316bf91))
- Removing, stopping or clearing a download that never finished puts its issues back to Wanted, and Wanted > Reset stuck snatched issues fixes ones already stuck. ([`e35cb6a`](https://github.com/issuarr/issuarr/commit/e35cb6a), [`6852979`](https://github.com/issuarr/issuarr/commit/6852979))

### Filing and the library

- Downloads > Needs attention lists files Issuarr couldn't file on its own, with the file's cover next to the suggested issue's, to file, rename, ignore or trash them; it opens about 9 times faster on large libraries. ([`b3891e2`](https://github.com/issuarr/issuarr/commit/b3891e2), [`413fb22`](https://github.com/issuarr/issuarr/commit/413fb22))
- The sidebar shows the Needs attention count on Needs attention itself. ([`4111968`](https://github.com/issuarr/issuarr/commit/4111968))
- The folder monitor reports what each pass filed and sent to Needs attention, says when a check was skipped, and Running now no longer shows Idle while auto-add is still working. ([`45c3205`](https://github.com/issuarr/issuarr/commit/45c3205), [`b6672d3`](https://github.com/issuarr/issuarr/commit/b6672d3))
- A series keeps its issue list after Recheck files. ([`3d76fad`](https://github.com/issuarr/issuarr/commit/3d76fad))

### Screens

- Wanted and Queue show the way from Wanted to the library as a flow line. ([`fde40e0`](https://github.com/issuarr/issuarr/commit/fde40e0))
- Running now uses the flow line's colours and shows a WebP library conversion while it runs. ([`bc668d1`](https://github.com/issuarr/issuarr/commit/bc668d1), [`9ba96f1`](https://github.com/issuarr/issuarr/commit/9ba96f1), [`741f55c`](https://github.com/issuarr/issuarr/commit/741f55c))
- Ledger: yellow means only Snatched; trades and Duplicates singles have their own colours, and hovering a bar explains it. ([`617c13e`](https://github.com/issuarr/issuarr/commit/617c13e), [`7f670e9`](https://github.com/issuarr/issuarr/commit/7f670e9))
- Search providers explain missing providers, the search order can be reordered, and wide screens use two columns. ([`d04531e`](https://github.com/issuarr/issuarr/commit/d04531e), [`202bab6`](https://github.com/issuarr/issuarr/commit/202bab6))
- Issuarr has a version number, shown at the bottom of the sidebar and on the About page with the commit it was built from. ([`eec78d3`](https://github.com/issuarr/issuarr/commit/eec78d3), [`a401ba4`](https://github.com/issuarr/issuarr/commit/a401ba4))

### Project

- Development happens on the `dev` branch (`:dev` image); `main` is for releases (`:latest`). Version tags like `v0.8.1` also build `0.8.1` and `0.8` images, and each image checks for updates against the branch it was built from. ([`40f171a`](https://github.com/issuarr/issuarr/commit/40f171a), [`bda8495`](https://github.com/issuarr/issuarr/commit/bda8495))
- This changelog, also a page on the website. ([`eb1311b`](https://github.com/issuarr/issuarr/commit/eb1311b))

## Before releases (2 to 11 October 2026)

These changes were made straight on `main`, before Issuarr had releases.

### 11 October 2026

- Unraid Community Applications search finds Issuarr when people look for Kapowarr. ([`d1dc0cd`](https://github.com/issuarr/issuarr/commit/d1dc0cd), [`430e1ad`](https://github.com/issuarr/issuarr/commit/430e1ad))
- Direct downloads that a restart left behind after an old JDownloader 2 attempt are picked up again instead of sitting in the queue. ([`7e0a9d8`](https://github.com/issuarr/issuarr/commit/7e0a9d8))
- Fixes from the review of parallel downloads: tidier failover, abort and restart handling. ([`f93dc41`](https://github.com/issuarr/issuarr/commit/f93dc41))
- Issuarr is listed in Unraid Community Applications, and the Unraid guide covers both ways to install it. The template moved to `templates/`. ([`c914c5a`](https://github.com/issuarr/issuarr/commit/c914c5a), [`a5b4e4f`](https://github.com/issuarr/issuarr/commit/a5b4e4f), [`4b6d95f`](https://github.com/issuarr/issuarr/commit/4b6d95f))
- Wanted has a "Search all" button that queues every wanted issue. The scheduled search still only queues issues added in the last 14 days. ([`73980e2`](https://github.com/issuarr/issuarr/commit/73980e2))
- A one-issue series matches its file on rescan even when the file name has no issue number. ([`6b66a68`](https://github.com/issuarr/issuarr/commit/6b66a68))
- File hosts (Mega, Mediafire, Pixeldrain) download several files at once; GetComics' own server still takes one at a time. ([`b1584f1`](https://github.com/issuarr/issuarr/commit/b1584f1))
- When a direct download fails, one failover worker picks the next source to try, for every failed download. ([`adc4aab`](https://github.com/issuarr/issuarr/commit/adc4aab))
- When JDownloader 2 gives up, Issuarr tries its own downloaders before GetComics direct. ([`cca7cae`](https://github.com/issuarr/issuarr/commit/cca7cae))
- GetComics downloads no longer block each other, record where the file went, and save cookies safely. ([`16a5ee7`](https://github.com/issuarr/issuarr/commit/16a5ee7))
- File-host downloads record their path, stop when aborted, and Mega gives up instead of hanging. ([`3003d0b`](https://github.com/issuarr/issuarr/commit/3003d0b))
- The queue shows progress and speed for every active direct download. ([`923c7d7`](https://github.com/issuarr/issuarr/commit/923c7d7))
- No failover loop on hosts only JDownloader 2 can fetch, one GetComics download survives a restart, and abort is honoured during failover. ([`217d27f`](https://github.com/issuarr/issuarr/commit/217d27f))
- Design notes for parallel direct downloads. ([`009e93a`](https://github.com/issuarr/issuarr/commit/009e93a), [`f361944`](https://github.com/issuarr/issuarr/commit/f361944), [`68e1a50`](https://github.com/issuarr/issuarr/commit/68e1a50))
- GetComics pack grabs no longer crash on a typo or on posts with a TPBs section. ([`f24e48c`](https://github.com/issuarr/issuarr/commit/f24e48c), [`d0c780b`](https://github.com/issuarr/issuarr/commit/d0c780b))
- Wanted hides "Show more" when nothing is left to show. ([`1ac5944`](https://github.com/issuarr/issuarr/commit/1ac5944))
- One download queue for every source (Usenet, torrents, direct downloads, JDownloader 2) with live progress, including annuals, story-arc issues and one-offs. ([`ca397f9`](https://github.com/issuarr/issuarr/commit/ca397f9), [`2f95cc4`](https://github.com/issuarr/issuarr/commit/2f95cc4), [`53166a9`](https://github.com/issuarr/issuarr/commit/53166a9))
- Pages fill the window width, and Library bars use the Ledger's issue-order bar. ([`9e916bb`](https://github.com/issuarr/issuarr/commit/9e916bb), [`69c9c26`](https://github.com/issuarr/issuarr/commit/69c9c26))
- An Unraid template, ready for Community Applications. ([`d88d734`](https://github.com/issuarr/issuarr/commit/d88d734), [`5f23e41`](https://github.com/issuarr/issuarr/commit/5f23e41))
- Issuarr ships its own publisher imprints list and fetches updates to it daily, so fresh installs map imprints too. ([`42bdfbe`](https://github.com/issuarr/issuarr/commit/42bdfbe))
- The web API is documented, including an OpenAPI 3.1 description; the docs say the update command only restarts in Docker. ([`9d699a8`](https://github.com/issuarr/issuarr/commit/9d699a8), [`8746803`](https://github.com/issuarr/issuarr/commit/8746803))
- Web API security: the UI's key is locked down, database queries are parameterized, and commands that crashed are fixed. ([`e14924f`](https://github.com/issuarr/issuarr/commit/e14924f))
- The documentation is published as a website on GitHub Pages. ([`0fc44a0`](https://github.com/issuarr/issuarr/commit/0fc44a0))
- The repository moved to the `issuarr` organization; links, update checks and the Docker image name (`ghcr.io/issuarr/issuarr`) followed. ([`b4acf2f`](https://github.com/issuarr/issuarr/commit/b4acf2f), [`d734e68`](https://github.com/issuarr/issuarr/commit/d734e68), [`1a40db7`](https://github.com/issuarr/issuarr/commit/1a40db7), [`2dc53a7`](https://github.com/issuarr/issuarr/commit/2dc53a7), [`7cdff95`](https://github.com/issuarr/issuarr/commit/7cdff95), [`eaf7175`](https://github.com/issuarr/issuarr/commit/eaf7175))
- Notifications say Issuarr instead of Mylar, and update checks follow Issuarr rather than the retired Mylar repository. ([`b4acf2f`](https://github.com/issuarr/issuarr/commit/b4acf2f), [`fa616bd`](https://github.com/issuarr/issuarr/commit/fa616bd))
- Guides for moving from Mylar3, JDownloader 2, and troubleshooting. ([`6fceed5`](https://github.com/issuarr/issuarr/commit/6fceed5))
- GetComics search fixes: pack search, digital series, unnumbered #1 issues and pack issue ranges. ([`10b24dc`](https://github.com/issuarr/issuarr/commit/10b24dc))
- Search accepts several words, and Manage issues no longer repeats what Wanted shows. ([`b115451`](https://github.com/issuarr/issuarr/commit/b115451))
- Redesigned Add series results, series settings, manage issues and rename preview. ([`2bc8763`](https://github.com/issuarr/issuarr/commit/2bc8763))
- Pull-list week numbers match TalkHard (weeks run Sunday to Saturday, no week 0), the database uses WAL mode only on local disks, and a volume ComicVine sets explicitly is kept, Volume 1 included. ([`be1cc45`](https://github.com/issuarr/issuarr/commit/be1cc45))
- Library bars show where the gaps are; missing issues are split into before, gap and after, with clearer buttons. ([`0e5c4ba`](https://github.com/issuarr/issuarr/commit/0e5c4ba))
- Settings rebuilt as labelled rows; About is its own page. ([`e08fee0`](https://github.com/issuarr/issuarr/commit/e08fee0))

### 10 October 2026

- The download log explains what clearing it does. ([`36dc5e6`](https://github.com/issuarr/issuarr/commit/36dc5e6))
- Fixed bugs reported on the retired Mylar3 project that still applied: post-processing could stop for good, story-arc searches queued the wrong issues, `*` stayed in renamed file names, SABnzbd failures were missed, and titles ending in a year lost the year. ([`9426f5e`](https://github.com/issuarr/issuarr/commit/9426f5e))

### 8 October 2026

- The series page's issue table has status pills, labelled actions and filter chips. ([`fb08363`](https://github.com/issuarr/issuarr/commit/fb08363))

### 7 October 2026

- The new Issuarr interface: one sidebar, a Ctrl K search, and custom CSS. ([`5998138`](https://github.com/issuarr/issuarr/commit/5998138))
- Issuarr logo in the sidebar, as the favicon and as the home-screen icon. ([`b00f383`](https://github.com/issuarr/issuarr/commit/b00f383), [`f7cdd83`](https://github.com/issuarr/issuarr/commit/f7cdd83), [`a459906`](https://github.com/issuarr/issuarr/commit/a459906), [`4459015`](https://github.com/issuarr/issuarr/commit/4459015), [`7b8d861`](https://github.com/issuarr/issuarr/commit/7b8d861))
- Tasks > Jobs and Downloads > Queue are real pages, plus Downloads > History and Failed, and Tasks > Logs. ([`d32e045`](https://github.com/issuarr/issuarr/commit/d32e045), [`05786ab`](https://github.com/issuarr/issuarr/commit/05786ab))
- Library as a wall of covers, a new series page header, and Add series separate from Ctrl K. ([`4aa9d2a`](https://github.com/issuarr/issuarr/commit/4aa9d2a))
- New Wanted, Calendar (pull list) and Upcoming pages. ([`1ec3f53`](https://github.com/issuarr/issuarr/commit/1ec3f53))
- New Tools pages: import and scan, post-processing, export, import results and WebP. ([`ef2845a`](https://github.com/issuarr/issuarr/commit/ef2845a))
- Ledger and Trades in the Issuarr style, with status bars. ([`7cf4b44`](https://github.com/issuarr/issuarr/commit/7cf4b44))
- Story Arcs: arc list, arc detail, reading list and CBL import. ([`2707e6d`](https://github.com/issuarr/issuarr/commit/2707e6d))
- README updates: images, backstory and how to help. ([`0c2f4f2`](https://github.com/issuarr/issuarr/commit/0c2f4f2), [`0a1faec`](https://github.com/issuarr/issuarr/commit/0a1faec), [`8d8f30b`](https://github.com/issuarr/issuarr/commit/8d8f30b))

### 6 October 2026

- A README that introduces Issuarr, the successor to Mylar, to new users. ([`8cc001b`](https://github.com/issuarr/issuarr/commit/8cc001b), [`51f1f3d`](https://github.com/issuarr/issuarr/commit/51f1f3d))
- A setting for the direct-download folder on the settings page. ([`559773b`](https://github.com/issuarr/issuarr/commit/559773b))
- Manage Comics loads its rows as data, so big libraries don't crash the tab. ([`01ef053`](https://github.com/issuarr/issuarr/commit/01ef053))

### 5 October 2026

- A wanted issue is downloaded from its own line in a GetComics post instead of the whole post. ([`b81b437`](https://github.com/issuarr/issuarr/commit/b81b437))
- Aborting a pack download undoes its Snatched marks. ([`6e9108f`](https://github.com/issuarr/issuarr/commit/6e9108f))
- Packs titled "<series> Complete" are accepted for that series. ([`9c13730`](https://github.com/issuarr/issuarr/commit/9c13730))
- Numbered annual series are searched by issue number. ([`8421b37`](https://github.com/issuarr/issuarr/commit/8421b37))
- File names with zero-padded reading-order numbers, or story-arc labels after them, are read correctly. ([`2791cb3`](https://github.com/issuarr/issuarr/commit/2791cb3), [`49561ba`](https://github.com/issuarr/issuarr/commit/49561ba))
- New API command `setComicLocation` points a series at another existing folder. ([`7dd18fb`](https://github.com/issuarr/issuarr/commit/7dd18fb))
- WebP conversion is faster: pages are encoded by a shared pool of workers and several files convert at once. The holding folder for originals is remembered after a preview. ([`7af0913`](https://github.com/issuarr/issuarr/commit/7af0913), [`25d3658`](https://github.com/issuarr/issuarr/commit/25d3658))

### 4 October 2026

- Optional WebP conversion on import, plus a guarded bulk converter. ([`961d49c`](https://github.com/issuarr/issuarr/commit/961d49c))
- Tagging fills in missing tags without overwriting existing ones; the WebP step repacks cbr files as cbz. ([`64823ef`](https://github.com/issuarr/issuarr/commit/64823ef))
- Post-processing unpacks zip and rar downloads from direct downloads, torrents, JDownloader 2 and the folder monitor, and finds GetComics packs. Pack issues upgrade owned files only under the normal duplicate rules. ([`599d8c5`](https://github.com/issuarr/issuarr/commit/599d8c5), [`fcb4e80`](https://github.com/issuarr/issuarr/commit/fcb4e80))
- Settings to delete archives after extraction and to ignore archives without enough comic pages. ([`05e9906`](https://github.com/issuarr/issuarr/commit/05e9906))
- Packs are matched against the whole watchlist; what nothing wants is moved or deleted so the monitored folder stays clear. ([`ffeb321`](https://github.com/issuarr/issuarr/commit/ffeb321))
- Optional: add the series of comics nothing on the watchlist wants, using ComicVine and the pack's release week. ([`9e4724c`](https://github.com/issuarr/issuarr/commit/9e4724c))
- Issues in dated pack folders are matched to their series by release date. ([`deabf38`](https://github.com/issuarr/issuarr/commit/deabf38))
- Only one post-processing job runs at a time, searches wait while post-processing or auto-add runs, and auto-added series are filed straight away. ([`e367a77`](https://github.com/issuarr/issuarr/commit/e367a77), [`a7bc268`](https://github.com/issuarr/issuarr/commit/a7bc268))
- A folder monitor and post-processing activity panel; the monitor no longer stays paused when enabled, and its passes never stack. ([`ff33be1`](https://github.com/issuarr/issuarr/commit/ff33be1), [`d77d06c`](https://github.com/issuarr/issuarr/commit/d77d06c))
- Job intervals can be edited from Activity / Jobs. ([`d77d06c`](https://github.com/issuarr/issuarr/commit/d77d06c))
- A failed direct or JDownloader 2 download retries the search when failed-download handling and auto-retry are on. ([`ccd3436`](https://github.com/issuarr/issuarr/commit/ccd3436))
- Abort and remove actually stop a running download. ([`cd08282`](https://github.com/issuarr/issuarr/commit/cd08282))
- Queue Management updates itself, reloads at startup, never queues the same thing twice, and shows speed, progress and time left. ([`5bcf12a`](https://github.com/issuarr/issuarr/commit/5bcf12a), [`70fe813`](https://github.com/issuarr/issuarr/commit/70fe813))
- Option to try GetComics direct last for large files; post sizes are read correctly. ([`62ac81c`](https://github.com/issuarr/issuarr/commit/62ac81c))
- Ledger: Trade Management tab, trade column, "Complete series" on missing issues, duplicate singles with an undo list, and better matching of collected issues. ([`b0b2cb7`](https://github.com/issuarr/issuarr/commit/b0b2cb7), [`fe507da`](https://github.com/issuarr/issuarr/commit/fe507da), [`4b7014a`](https://github.com/issuarr/issuarr/commit/4b7014a), [`919b708`](https://github.com/issuarr/issuarr/commit/919b708), [`20f9535`](https://github.com/issuarr/issuarr/commit/20f9535))
- Ledger: Wanted counts, status filter, keyboard selection and sticky action bars; select-all can unselect again. ([`2727ee9`](https://github.com/issuarr/issuarr/commit/2727ee9), [`8dea186`](https://github.com/issuarr/issuarr/commit/8dea186))
- Metron was tried as a second source for collected-edition contents and then removed. ([`5556c34`](https://github.com/issuarr/issuarr/commit/5556c34), [`5ed829a`](https://github.com/issuarr/issuarr/commit/5ed829a), [`00483c7`](https://github.com/issuarr/issuarr/commit/00483c7), [`a36b727`](https://github.com/issuarr/issuarr/commit/a36b727))
- Refreshing skips annual lookups when annual integration is off, and pack dates refresh only the newest volume of a series. ([`186ea36`](https://github.com/issuarr/issuarr/commit/186ea36), [`bbfe98a`](https://github.com/issuarr/issuarr/commit/bbfe98a))
- A solid header with a Library link and the current page, page actions beside the title, and underlined tabs. ([`3c3ed09`](https://github.com/issuarr/issuarr/commit/3c3ed09))
- The direct-download queue worker survives an item error; mirror routing and Cloudflare handling on the GetComics file server are fixed; JDownloader 2 jobs are tracked by package. ([`3e949d9`](https://github.com/issuarr/issuarr/commit/3e949d9), [`b7bd77f`](https://github.com/issuarr/issuarr/commit/b7bd77f))

### 3 October 2026

- The Ledger: a missing-issue list and collected-edition coverage page. ([`038c71f`](https://github.com/issuarr/issuarr/commit/038c71f))
- Metron reprint lists and a Metron token setting (later removed). ([`25abf90`](https://github.com/issuarr/issuarr/commit/25abf90), [`b51c41a`](https://github.com/issuarr/issuarr/commit/b51c41a))
- Direct downloads try the GetComics server through FlareSolverr first and send mirrors to JDownloader 2 if that fails. Download sources can be ordered, Pixeldrain usage is shown and a Pixeldrain API key can be set. ([`34f4c97`](https://github.com/issuarr/issuarr/commit/34f4c97), [`86e81ee`](https://github.com/issuarr/issuarr/commit/86e81ee))
- FlareSolverr can be set up in Search providers > DDL. ([`5bb4e90`](https://github.com/issuarr/issuarr/commit/5bb4e90))
- JDownloader 2 downloads are judged per package and fall back to the built-in downloader; finished jobs are cleared. ([`ec31023`](https://github.com/issuarr/issuarr/commit/ec31023))
- An issue is marked Failed when every download link fails or a JDownloader 2 download can't complete. ([`7b06962`](https://github.com/issuarr/issuarr/commit/7b06962), [`80382d8`](https://github.com/issuarr/issuarr/commit/80382d8))
- Annuals aren't counted in Have when annual integration is off, and annual groups show expanded on the series page. ([`ab4fdd5`](https://github.com/issuarr/issuarr/commit/ab4fdd5), [`07b8f73`](https://github.com/issuarr/issuarr/commit/07b8f73))

### 2 October 2026

- Library scans and mass imports can be guarded, stopped, resumed and tracked, with a status panel and a header indicator. ([`f71c530`](https://github.com/issuarr/issuarr/commit/f71c530), [`2f5583b`](https://github.com/issuarr/issuarr/commit/2f5583b), [`27e88da`](https://github.com/issuarr/issuarr/commit/27e88da), [`3b95746`](https://github.com/issuarr/issuarr/commit/3b95746), [`9cc5407`](https://github.com/issuarr/issuarr/commit/9cc5407), [`6385a1a`](https://github.com/issuarr/issuarr/commit/6385a1a), [`f3debb1`](https://github.com/issuarr/issuarr/commit/f3debb1), [`4fee17d`](https://github.com/issuarr/issuarr/commit/4fee17d))
- ComicVine rate limits are waited out instead of being read as empty results, and missing ComicVine data fails cleanly. ([`0e4319b`](https://github.com/issuarr/issuarr/commit/0e4319b), [`51dac34`](https://github.com/issuarr/issuarr/commit/51dac34), [`a5124fb`](https://github.com/issuarr/issuarr/commit/a5124fb))
- Library sync never drops files the ComicVine lookup couldn't match. ([`5d247df`](https://github.com/issuarr/issuarr/commit/5d247df))
- Weekly pull-list week numbers are handled as numbers. ([`e6bd061`](https://github.com/issuarr/issuarr/commit/e6bd061))
- The API's refreshComic includes the series year. ([`39bb4a4`](https://github.com/issuarr/issuarr/commit/39bb4a4))
- The Discord test reports success correctly. ([`c4703b1`](https://github.com/issuarr/issuarr/commit/c4703b1))
- A linuxserver.io-compatible Docker image published to GitHub's container registry. ([`e33d667`](https://github.com/issuarr/issuarr/commit/e33d667), [`088dce0`](https://github.com/issuarr/issuarr/commit/088dce0), [`4965931`](https://github.com/issuarr/issuarr/commit/4965931))
