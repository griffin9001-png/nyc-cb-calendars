# Where each community board posts meetings and agendas

Checked for all 59 boards on 2026-12-03. The weekly scheduled task reads the same list (its "KNOWN AGENDA LOCATIONS" section); update both when a board moves its agendas.

## Linking rule for src ("View full details")

Every meeting's src is the most specific public page for that meeting, in this order:
1. The agenda file itself when the listing links one: a Google Drive AGENDA file in a Google Calendar description (use https://drive.google.com/file/d/<id>/view), an agenda PDF, a notice post, or the monthly committee agenda Google Doc (Manhattan CB7: https://docs.google.com/document/d/<doc id>/edit).
2. The meeting's own event page (cbmanhattan/cbbronx/cbbrooklyn /event/... pages, cb8m.com/meetings/E<number>, cb12m.org/en/calendar/<slug>, brooklyncb11.org/event/..., cb14brooklyn.com/meeting/...).
3. Otherwise the board page that shows the meeting with its details (the page embedding the board's Google Calendar, the calendar page that prints agendas inline), never the board's homepage when a calendar page exists.
Do not use Google Calendar event links (they ask many visitors to sign in) or dl.airtable.com attachment links (they expire). Re-check src on kept meetings each week: when an agenda file appears, switch src to it.

## Fetching notes

- FETCHING: www.nyc.gov pages and PDFs work with WebFetch or curl but block headless browsers; pages marked (browser) build their content with JavaScript, so open them with the pre-installed Playwright Chromium.
- GOOGLE CALENDAR FEEDS: where a board's calendar is a public Google Calendar, read its iCal feed https://calendar.google.com/calendar/ical/<calendar id with @ as %40>/public/basic.ics for every meeting date, time, room and description; descriptions often hold the agenda or an AGENDA link (a Google Drive file reads as text via https://drive.google.com/uc?export=download&id=<file id>; a Google Doc via https://docs.google.com/document/d/<doc id>/export?format=txt). These feeds list many committee meetings the boards' web pages omit: add them all.

## Manhattan

- **CB1**: committee agendas https://manhattancb1.cityofnewyork.us/meetings/committee-meetings-and-agendas/ , full board /meetings/full-board-meeting-and-agenda/ .
- **CB2**: each event page under https://cbmanhattan.cityofnewyork.us/cb2/event/... carries the full agenda; open every event in the window and drop any marked CANCELLED.
- **CB3**: https://www.nyc.gov/site/manhattancb3/calendar/calendar.page prints every meeting with its agenda.
- **CB4**: agendas and materials sit in the Dropbox folder linked from https://tinyurl.com/MCB4Agendas ; if it cannot be read, say so in the summary; dates from https://cbmanhattan.cityofnewyork.us/cb4/events/month/<YYYY-MM>/ .
- **CB5**: www.cb5.org blocks automated access (Cloudflare 403 to curl and headless browsers); try WebFetch, then WebSearch "Manhattan Community Board 5" + committee + month; if neither works, keep schedule entries and say so.
- **CB6**: https://cbsix.org/meetings-calendar/ prints each committee's agenda inline.
- **CB7**: https://www.mcb7.org/#/meetings (browser) lists every meeting; agendas are Google Docs linked there as "View Current Committee Agendas" (one doc per month for all committees, currently https://docs.google.com/document/d/1etoS315bK_W3UKgGoW5-aS3GSkbC34ywK6NFDNld6-U ) and "View Full Board Agenda" (currently https://docs.google.com/document/d/1Kw7Us-fWlbeT8AGS4F7e2cIus6d9OroXORTK-3U4joI ); read them with /export?format=txt and re-check the links each week.
- **CB8**: https://cb8m.com/meetings lists every meeting; each https://cb8m.com/meetings/E<number> page prints the agenda; drop meetings marked CANCELED.
- **CB9**: Google Calendar g4b54u7hbpp1b6p63gp0n97448@group.calendar.google.com (the calendar on https://www.cb9m.org/cal_events ); no separate agenda page was found, so use the event descriptions and https://www.cb9m.org announcements.
- **CB10**: committee agendas are on each event page https://cbmanhattan.cityofnewyork.us/cb10/event/... ; full board agendas at https://cbmanhattan.cityofnewyork.us/cb10/meetings/agendas/ .
- **CB11**: Airtable calendar https://airtable.com/embed/appedcOCWGdk7kppK/shrEZxc5vi8McZNFb/tblNt0o4xr7gTHHoY?date=<YYYY-MM>-01&mode=month (browser) shows every meeting with its agenda PDF on dl.airtable.com.
- **CB12**: each meeting has its own page https://cb12m.org/en/calendar/<slug> with the time and an agenda PDF on cdn.sanity.io; cdn.sanity.io blocks WebFetch, so take the agenda from the meeting page text, curl, or a search snippet, and if none has it, mark it not posted and list it in the summary.

## Bronx

- **CB1**: committee agendas https://www.nyc.gov/site/bronxcb1/calendar/committee-meeting-agendas.page , full board /calendar/board-meeting-agendas.page , monthly calendar PDF on /calendar/calendar.page .
- **CB2**: https://www.nyc.gov/site/bronxcb2/meetings/agendas.page .
- **CB3**: no agenda page; monthly calendar PDFs on https://www.nyc.gov/site/bronxcb3/calendar/calendar.page (/assets/bronxcb3/pdf/calendar/<YYYY>/<YYYY>-<Month>-Calendar.pdf).
- **CB4**: full board agendas https://www.nyc.gov/site/bronxcb4/meetings/board-meeting-agendas.page ; calendar PDFs /calendar/calendar.page .
- **CB5**: general board agendas https://www.nyc.gov/site/bronxcb5/agendas/agendas.page ; calendar PDF on /calendar/calendar.page (may cover several months, e.g. October-2026December-2026.pdf).
- **CB6**: event pages https://cbbronx.cityofnewyork.us/cb6/events/list/ and agendas https://cbbronx.cityofnewyork.us/cb6/meetings/agendas/ (yearly subpages such as /cb6/<YYYY>-agendas/; the Google Drive folder linked there).
- **CB7**: no agenda page; monthly calendar PDF https://www.nyc.gov/assets/bronxcb7/downloads/pdf/calendar/<Month>-<YYYY>.pdf .
- **CB8**: full board agendas https://cbbronx.cityofnewyork.us/cb8/board-agendas/ ; committee agendas are linked from the monthly calendar PDF and named like /cb8/wp-content/uploads/sites/3/<YYYY>/<MM>/Agenda_<Committee>_<Month>-<YYYY>.pdf .
- **CB9**: monthly calendar PDF linked on https://www.nyc.gov/site/bronxcb9/calendar/calendar.page (now named /assets/bronxcb9/pdf/BXCB9-<Mon>-<YYYY>-Calendar.pdf).
- **CB10**: https://www.nyc.gov/site/bronxcb10/calendar/calendar.page links the monthly calendar, a "<Month> <YYYY> Agenda" file with the committee agendas and the board meeting packet (/assets/bronxcb10/downloads/pdf/agendas/<YYYY>/).
- **CB11**: https://www.nyc.gov/site/bronxcb11/meetings/agendas.page : one PDF per committee per month under /assets/bronxcb11/downloads/pdf/meetings/agendas/<YYYY>/<MM>/<committee>.pdf .
- **CB12**: agendas https://www.nyc.gov/site/bronxcb12/minutes/agendas.page (often months behind; say so when the current one is missing).

## Brooklyn

- **CB1**: committee notice PDFs (each holds the agenda) https://www.nyc.gov/site/brooklyncb1/meetings/notices.page , board agendas /meetings/agendas.page .
- **CB2**: Google Calendar bk02public@gmail.com (the calendar on https://cbbrooklyn.cityofnewyork.us/cb2/calendar/ ); each event description carries an "AGENDA" link to a Google Drive PDF once posted.
- **CB3**: Google Calendar bk03@cb.nyc.gov (embedded on https://www.nyc.gov/site/brooklyncb3/calendar/calendar.page ) for all meetings; agendas at /site/brooklyncb3/meetings/agendas.page (last updated 2025; say so if still stale).
- **CB4**: full board agendas https://www.nyc.gov/site/brooklyncb4/calendar/agendas.page ; committee documents in the Airtable "BK CB4 Committee Documents" linked from /calendar/calendar.page (browser).
- **CB5**: https://www.nyc.gov/site/brooklyncb5/meetings/meetings.page gives standing committee rules only; no agenda page exists.
- **CB6**: each event page https://brooklyncb6.cityofnewyork.us/event/... prints the agenda (list at /events/category/upcoming-meetings/list/).
- **CB7**: the board's own site, not nyc.gov (its nyc.gov pages are empty): https://cbbrooklyn.cityofnewyork.us/cb7/events/list/?tribe-bar-date=<YYYY-MM>-01 lists every meeting with its agenda; also /cb7/all-committees/committee-agendas/ and /cb7/meetings/board-meeting-agendas/ .
- **CB8**: the board's own site https://www.brooklyncb8.org/meetings/ embeds Google Calendar u0jm9q72uejq6doel8n061pngs@group.calendar.google.com, whose descriptions hold the agendas.
- **CB9**: https://www.nyc.gov/site/brooklyncb9/about/agendas.page : one PDF per committee per month (e.g. Housing-Committee-Agenda-<Month><YYYY>.pdf) plus the general board agenda.
- **CB10**: each event page https://cbbrooklyn.cityofnewyork.us/cb10/event/... prints the agenda.
- **CB11**: notice posts on https://www.brooklyncb11.org/ ("Notice of Meeting", "General Meeting and Public Hearing") carry the agenda; drop posts marked [CANCELLED].
- **CB12**: agenda PDFs /assets/brooklyncb12/downloads/pdf/<N>-<Month>-<YYYY>-Agenda.pdf and the Google Drive folder linked on https://www.nyc.gov/site/brooklyncb12/index.page ; its /meetings/ pages still show 2025.
- **CB13**: no agenda page; https://www.nyc.gov/site/brooklyncb13/index.page lists upcoming meetings; minutes at /minutes/minutes.page .
- **CB14**: each meeting page https://cb14brooklyn.com/meeting/... lists its agenda.
- **CB15**: https://www.nyc.gov/site/brooklyncb15/meetings/meetings.page describes each committee meeting; board schedule /meetings/board-meetings.page .
- **CB16**: https://www.nyc.gov/site/brooklyncb16/about/calendar.page prints a Webex link and password for each committee meeting; use them for online.
- **CB17**: each event page https://cbbrooklyn.cityofnewyork.us/cb17/event/... (Webex link in the text).
- **CB18**: full board agendas https://www.nyc.gov/site/brooklyncb18/meetings/agendas.page , committee notices with items /meetings/committee-meetings.page .

## Queens

- **CB1**: committee agenda PDFs https://www.nyc.gov/site/queenscb1/calendar/committee-meeting-agendas.page (each prints the public Zoom link, ID and passcode); board agendas /calendar/board-meeting-agendas-minutes.page .
- **CB2**: board agendas /site/queenscb2/meetings/meeting-agendas-minutes.page and committee agendas /meetings/committee-agendas-minutes.page .
- **CB3**: https://queenscb3.cityofnewyork.us/committee-meetings/ and /board-meetings/ (each "MORE INFO" page); /agendas-and-reports/ was empty when checked.
- **CB4**: monthly newsletter PDFs with the board agenda https://www.nyc.gov/site/queenscb4/newsletters/newsletters.page .
- **CB5**: board agenda https://www.nyc.gov/site/queenscb5/meetings/agendas.page , committee notice PDFs /meetings/notices.page .
- **CB6**: Google Calendar queenscb6secretary@gmail.com (embedded on /site/queenscb6/calendar/calendar.page ); descriptions carry the agendas.
- **CB7**: board agendas https://www.nyc.gov/site/queenscb7/meetings/agendas.page .
- **CB8**: board agendas /site/queenscb8/meetings/board-meeting-agendas.page , committee agendas /meetings/committee-agendas.page , notices /meetings/meeting-notices.page .
- **CB9**: /site/queenscb9/meetings/agendas.page .
- **CB10**: /site/queenscb10/meetings/agendas-minutes.page .
- **CB11**: /site/queenscb11/meetings/meetings.page (dates only) and the "CB Weekly Digest" Google Doc linked on its homepage.
- **CB12**: /site/queenscb12/meetings/agendas.page and monthly calendar PDFs /calendar/calendar.page .
- **CB13**: Google Calendar seeqcb13@gmail.com (embedded on /site/queenscb13/calendar/calendar.page ; descriptions carry Zoom details); its nyc.gov agenda pages stop at December 2025.
- **CB14**: /site/queenscb14/calendar/calendar.page links each board and committee agenda PDF.

## Staten Island

- **CB1**: full board agendas https://www.nyc.gov/site/statenislandcb1/meetings/agenda.page and the monthly calendar-and-agendas PDF on /meetings/meetings.page .
- **CB2**: /site/statenislandcb2/meetings/full-board-agendas.page and the monthly calendar PDF on /meetings/calendar.page .
- **CB3**: no agenda page; monthly calendar PDF on /site/statenislandcb3/meetings/meetings.page .

## Gaps found on 2026-12-03

These boards had meetings on their calendars that `data.js` did not include, because the weekly task was reading the wrong page:

- Manhattan CB7: no meetings in data; mcb7.org lists December meetings with Google Doc agendas.
- Manhattan CB8, CB9, CB11: one or two entries in data; their calendars list most committee meetings.
- Brooklyn CB2, CB3, CB7, CB8, CB9: one schedule-based entry each; their Google Calendars, event lists or agenda pages list the December committee meetings.
