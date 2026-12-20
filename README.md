# PDGo Queue — Requirements and Specifications

**Status:** First draft

## 1. Purpose Statement

The purpose of PDGo Queue is to download, monitor, edit, and
upload large quantities of public-domain files for archivists,
enabling fast public-domain file transfer to Wikimedia Commons
and the PDGo site.

## 2. Initial Scope

For now, development will focus on a test case involving
retrieving 100 music files and their associated metadata at
a time from a specific Internet Archive playlist.

### Item Filtering Rules

The initial test uses the **78 RPMs and Cylinder Recordings**
collection filtered to **1925**, corresponding to the search
`collection:78rpm AND year:1925`. [Source collection](https://archive.org/details/78rpm?and%5B%5D=year%3A%221925%22)

- Each accepted item must contain **one song**.
- Multiple files or versions of that same song are acceptable,
  including raw and cleaned-up recordings and different audio formats.
- Reject items containing multiple different songs, such as collections
  or compilations.
- Every accepted item must have an accompanying record image or artwork.
  Generated thumbnails, waveforms, and spectrograms alone do not satisfy
  this requirement. Reject items without a qualifying image.

The following examples define the intended filtering behavior.

- **Accept** Glen Oswald's *Feelin' Kind O' Blue*. Its raw and
  cleaned-up recordings are versions of the same song, and it has a
  record image. [Archive item](https://archive.org/details/GlenOswaldHisOrchFeelinKindOBlue)
- **Reject** *Johnny Marvin Collection 1925–1935*. It contains many
  different songs. [Archive item](https://archive.org/details/JohnnyMarvinCollection1925-1935)
- **Accept** *Tokio Blues*. It contains one song and has a record
  image. [Archive item](https://archive.org/details/78_tokio-blues_ace-brigode-and-his-14-virginians-irving-berlin_gbia0083034b)
- **Reject** *Charleston (Fox Trot)* at `charleston1925`. It lacks a
  qualifying record image or artwork. [Archive item](https://archive.org/details/charleston1925)

### Metadata Test

Run `python3 download_1925_metadata.py` to save metadata for 100
qualifying items in `downloads/test_1925_metadata/`. Each JSON file
uses the item's exact Archive identifier followed by `.json`.
This operation downloads metadata only and checks image availability
through the item's file list.

The current script groups audio derivatives by their source files and
compares titles and recognizable transfer labels. It skips ambiguous
items and requires an available MP3. Its decisions rely on metadata,
so incorrectly labelled audio or images can still pass. Human review
is needed to confirm the actual contents.

### Local Metadata Interface

The HTMX interface runs on a local Express server written in TypeScript.
It starts the existing Python downloader and shows accepted-item progress,
skipped items, run activity, and links to saved JSON files.
This initial interface supports the fixed 100-item 1925 metadata operation.

Install Node.js 24 or later and Python 3, then run these commands from
`pdgo_queue`.

```sh
npm install
npm start
```

Open http://127.0.0.1:3000 and select **Download 100 metadata files**.
The page updates while the job runs. Repeated clicks or multiple browser
tabs share one active job. Existing metadata is reused by the downloader.
Keep the server running until the job finishes.

Metadata is saved in `downloads/test_1925_metadata/`, and each run's
activity is saved in `logs/`. Both directories are ignored by Git.
Restarting the server resets its progress display, while saved metadata
and activity logs remain available on disk. Run `npm run check` to check
the TypeScript code.

### ETL Workflow

1. **Extract metadata and images**
   - Determine what files will be downloaded.
   - Determine the quantity and size of incoming data.
   - Identify potential challenges detectable through metadata.
   - Download images at this stage due to their smaller size.

2. **Approval**
   - Review extracted metadata and images.
   - Approve the extraction of audio files.

3. **Extract audio**
   - Download the actual sound files.
   - Log extraction errors and display them in the frontend.

4. **Transform**
   - Standardize extracted data for PDGo Music.

5. **Load**
   - Upload or transfer files and metadata to the PDGo Music
     data source so they can be accessed through its frontend.

## 3. Technical Specifications

| Component | Technology |
|---|---|
| Frontend | HTMX, CSS, JavaScript |
| Backend | Node.js, Express, TypeScript |
| Internet Archive extraction | Direct HTTP fetching |

For Internet Archive files, yt-dlp is not necessary.

## 4. High-Level Requirements

### Core Requirements

- Extract media and metadata from external sources.
- Queue and manage download jobs.
- Display download progress and job statuses.
- Maintain persistent error and activity logs.
- Detect failed or corrupted downloads.
- Support retrying failed jobs.
- Transform extracted data into standardized formats.
- Store and archive downloaded media.
- Integrate with other PDGo projects.

### Future Requirements

- Support additional scraping sources.
- Upload files to Wikimedia Commons in bulk.
- Edit videos directly through the frontend.

## 5. User Stories

- As an administrator, I want to submit external URLs to a
  download queue so that I can automatically download music
  and films.

- As an administrator, I want to edit downloaded videos so
  that I can remove copyrighted or unoriginal elements.

- As a user or administrator, I want to monitor download
  progress, job statuses, and error logs so that I can
  identify and resolve failures.

- As an administrator, I want to upload finished files in
  bulk to Wikimedia Commons so that they can be preserved
  over the long term.

## 6. Data Sources

| Source | Implementation |
|---|---|
| Internet Archive | Initial |
| YouTube | Future |
| OK.ru | Future |

## 7. Risks and Unknowns

### Download Failures

Unexpected download failures will occur. Extraction logic
will need to evolve to accommodate these problems, making
persistent logging necessary.

### Error Visibility

How will backend errors be captured, persistently logged,
and surfaced through the frontend rather than remaining
exclusively in server-side logs?

Display user-relevant errors while keeping sensitive
diagnostic details in backend logs.

## 8. Open Questions

### Extraction

- Is there an existing framework specifically designed
  to retrieve files from the Internet Archive?

### Storage

- What is the most efficient way to store downloaded files?
- Should storage be cloud-based, local, or hybrid?

### File Integrity

- How will corrupted files be detected automatically?

### Frontend

- What interface elements will be necessary?
- How should download progress and status bars work?
- Generate frontend mockups using ChatGPT.

### Existing Software and Inspiration

- Are there similar applications that could provide
  architectural or interface inspiration?
- Investigate BitTorrent clients as a potential reference
  for queue management and progress monitoring.
