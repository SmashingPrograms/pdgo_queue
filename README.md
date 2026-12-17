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