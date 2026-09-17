# Pattern: File processing

## Projects inspected

B, C, I, J, and K contain substantive file flows; all repositories were searched. No production use of the framework `FileImportProcess` abstraction was found. Deep traces: K refugee Excel import/export, B campaign token import/export, J generated application documents, and I shipping documents.

## Implementation A — explicit API upload → parser → row validator → bulk repository (Project K)

### Files/classes and architecture

- [`Endpoints/Refugees/AddProfiles.cs`](<../../../production/Project-K/30 Client/32 Web and Api/App.Client.Web/Endpoints/Refugees/AddProfiles.cs>) reads uploaded files from API context, validates the collection, and maps profile type.
- Core [`Refugees/AddProfiles.cs`](<../../../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Refugees/AddProfiles.cs>) loads existing active profiles, composes the parser, and bulk-upserts.
- [`GetRefugeesDataFromExcelFile.cs`](<../../../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Refugees/Import/GetRefugeesDataFromExcelFile.cs>) checks exact headers, parses rows, calls [`ValidateExcelDataAndCreateRefugeeObject.cs`](<../../../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Refugees/Import/ValidateExcelDataAndCreateRefugeeObject.cs>), and stores the original file.

Advantages: transport/parsing/domain validation/persistence are distinct stages; existing state is available for cross-row rules; bulk write is efficient. Concerns: exact headers are brittle; some faults collapse to generic errors; `Enum.TryParse` failure can leave a default profile type; column 25/26 mapping appears inconsistent with the declared headers; EPPlus license configuration requires production review.

## Implementation B — focused multi-format extraction (Project B)

B [`ExtractTokensFromFile.cs`](<../../../production/Project-B/05 Core/03 Processes/CampaignBuilderTool/ExtractTokensFromFile.cs>) accepts CSV/XLS/XLSX, validates extension/header/cells, parses typed values, returns localized precise faults, and logs format failures. [`GenerateTokensFile.cs`](<../../../production/Project-B/05 Core/03 Processes/CampaignBuilderTool/GenerateTokensFile.cs>) uses `CsvFileExportProcess` with declarative mapping.

Advantages: clear format contract and diagnostics; parser is independently testable; framework export abstraction minimizes formatting code. Concerns: extension is not content validation; large files appear memory-bound; upload limits/malware handling are outside the process.

## Implementation C — declarative export (Project K)

K [`ExportRefugeeProfiles.cs`](<../../../production/Project-K/30 Client/32 Web and Api/App.Client.Web/Endpoints/Refugees/ExportRefugeeProfiles.cs>) returns `FileResult`; Core [`ExportRefugeeData.cs`](<../../../production/Project-K/20 Domain/24 Processes/App.Domain.Processes/Refugees/Export/ExportRefugeeData.cs>) extends `ExcelFileExportProcess` and defines column mapping. This is concise, but the “Recommended Destination” column maps `SettlementNeeds`, suggesting schema drift.

## Differences

K import is a complete staged aggregate update; B is the strongest reusable parser/diagnostic example; framework export base classes are used in both B/K, whereas the import base is not. J generates PDFs/attachments as part of distributed submission rather than a user upload; I stores/prints carrier documents.

## Signals mechanisms involved

API context/files, `FileResult`, `CsvFileExportProcess`, `ExcelFileExportProcess`, composition, validation faults, repository bulk operations, and distributed document work.

## Relationship to Boilerplate

Boilerplate does not establish a production file workflow. Current Signals primitives support output well, but production evidence favors explicit staged import processes over an unused generic import abstraction.

## Candidate preferred approach

At the edge enforce size/count/content-type and sanitize metadata; parse into a versioned intermediate row model; validate headers and rows with precise locations; separate parsing from domain mapping; decide atomic versus partial import explicitly; persist source/checksum/outcomes; use a repository transaction for atomic batches; stream or stage large files; and declaratively map verified exports.

## Possible legacy approaches

Trusting file extension, exact unversioned headers, silent enum defaults, column-number coupling, generic all-file failure without row diagnostics, memory-loading unbounded files, and hand-coded exports when framework mapping suffices.

## Confidence

**Confidence: MEDIUM.** The staged flow is well evidenced, but infrastructure controls are not visible in the repositories.

## Questions requiring human judgement

- Are K columns 25/26 and “Recommended Destination” mappings defects or intentional compatibility?
- Must imports be atomic, partially accepted, or previewed before commit?
- What production upload scanning, size, retention, and EPPlus licensing policies apply?
