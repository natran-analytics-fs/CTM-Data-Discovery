# CTM (CallTrackingMetrics) — Complete Schema Discovery

> Generated: 2026-04-10
> Source: Live API responses from account 448519 + CTM API documentation + Postman collection
> Purpose: Map all CTM data entities for replication into Supabase (PostgreSQL) for Power BI analytics

---

## Table of Contents

1. [Overview & API Basics](#overview--api-basics)
2. [Core Data Entities](#core-data-entities)
   - [Calls / Activities](#1-calls--activities-primary-entity)
   - [Agents](#2-agents)
   - [Tracking Numbers](#3-tracking-numbers)
   - [Tracking Sources](#4-tracking-sources)
   - [Contact Lists & Contacts](#5-contact-lists--contacts)
   - [Text Messages (SMS/MMS)](#6-text-messages-smsmms)
   - [Form Submissions (FormReactor)](#7-form-submissions-formreactor)
   - [Call Settings / Queues](#8-call-settings--queues)
   - [Tags](#9-tags)
   - [Sales Records](#10-sales-records)
3. [Nested / Embedded Objects](#nested--embedded-objects)
   - [Call Path (Routing Steps)](#call-path-routing-steps)
   - [Call Legs](#call-legs)
   - [Google Analytics Data](#google-analytics-data)
   - [Paid Media Data](#paid-media-data)
4. [Entity Relationships](#entity-relationships)
5. [Pagination & Rate Limits](#pagination--rate-limits)
6. [Incremental Sync Strategy](#incremental-sync-strategy)
7. [Analytics Value Assessment](#analytics-value-assessment)

---

## Overview & API Basics

| Property | Value |
|---|---|
| **API Type** | RESTful, JSON responses |
| **Base URL** | `https://api.calltrackingmetrics.com/api/v1/accounts/{account_id}/` |
| **Auth** | HTTP Basic (Access Key + Secret Key) |
| **Rate Limit** | 10 requests/second |
| **Account ID** | `448519` |
| **Pagination** | `page` + `per_page` query params (default 10, max varies) |

---

## Core Data Entities

### 1. Calls / Activities (PRIMARY ENTITY)

**Endpoint:** `GET /calls` or `POST /calls/search.json`
**Volume:** High — this is the primary analytics dataset
**Sync Strategy:** Incremental via `start_date` / `end_date` filters + `unix_time` watermark

#### Full Field Schema

| Field | Postgres Type | Nullable | Example | Analytics Use |
|---|---|---|---|---|
| `id` | `bigint` PRIMARY KEY | No | `4090831682` | Unique call identifier |
| `account_id` | `integer` | No | `448519` | Multi-account filtering |
| `caller_number` | `text` | Yes | `"+17135428022"` | Caller identification |
| `caller_number_format` | `text` | Yes | `"(713) 542-8022"` | Display format |
| `caller_number_bare` | `text` | Yes | `"7135428022"` | Join key for dedup |
| `tracking_number_id` | `integer` | Yes | `4280493` | FK → tracking_numbers |
| `tracking_number` | `text` | Yes | `"+17139001994"` | Which number received call |
| `tracking_label` | `text` | Yes | `"Customer Care - Houston"` | Department/queue label |
| `direction` | `text` | No | `"inbound"` | Inbound vs outbound split |
| `status` | `text` | No | `"answered"` | Call outcome |
| `call_status` | `text` | Yes | `"in progress"` | Granular status |
| `dial_status` | `text` | Yes | `"ringing"` | Dial state |
| `talk_time` | `integer` | No | `0` | Conversation seconds |
| `ring_time` | `integer` | No | `12` | Time ringing |
| `hold_time` | `integer` | No | `0` | Time on hold |
| `wait_time` | `integer` | No | `0` | Time in queue |
| `duration` | `integer` | No | `12` | Total duration (seconds) |
| `called_at` | `timestamptz` | No | `"2026-03-17 01:36 PM -05:00"` | Primary timestamp |
| `unix_time` | `bigint` | No | `1773772560` | Unix epoch — watermark key |
| `name` | `text` | Yes | `"Mei Wong"` | Caller name |
| `cnam` | `text` | Yes | `"DANIEL WONG"` | Carrier caller ID name |
| `email` | `text` | Yes | `"meicwong2012@gmail.com"` | Caller email |
| `city` | `text` | Yes | `"Missouri City"` | Geo — city |
| `state` | `text` | Yes | `"TX"` | Geo — state |
| `country` | `text` | Yes | `"US"` | Geo — country |
| `carrier` | `text` | Yes | `"Verizon Wireless"` | Phone carrier |
| `is_new_caller` | `boolean` | No | `false` | First-time caller flag |
| `source` | `text` | Yes | `"Not Assigned"` | Marketing source name |
| `source_id` | `integer` | Yes | `1861168` | FK → tracking_sources |
| `tgid` | `integer` | Yes | `7498170` | Tag group ID |
| `agent_id` | `text` | Yes | `"USRC30FF..."` | FK → agents |
| `agent_name` | `text` | Yes | `"Cynthia Rae-Castro"` | Denormalized agent name |
| `agent_email` | `text` | Yes | `"cynthia@natran.com"` | Denormalized agent email |
| `left_talk_time` | `integer` | Yes | `0` | Left channel (caller) talk secs |
| `right_talk_time` | `integer` | Yes | `0` | Right channel (agent) talk secs |
| `visitor` | `boolean` | No | `false` | Tracked website visitor |
| `visitor_sid` | `text` | Yes | `""` | Visitor session ID |
| `excluded` | `boolean` | No | `false` | Excluded from reporting |
| `redacted` | `boolean` | No | `false` | PII redacted |
| `likelihood` | `float` | Yes | `null` | Conversion likelihood score |
| `notes` | `text` | Yes | `""` | Call notes |
| `latitude` | `float` | Yes | `29.3305` | Caller latitude |
| `longitude` | `float` | Yes | `-94.8002` | Caller longitude |
| `day` | `text` | Yes | `"Tuesday"` | Day of week |
| `month` | `text` | Yes | `"March"` | Month name |
| `hour` | `text` | Yes | `"01PM"` | Hour bucket |
| `sid` | `text` | Yes | `"CAd5cb34da..."` | Twilio SID |
| `indexed_at` | `float` | Yes | `1773772579.06` | Index timestamp |
| `parent_id` | `bigint` | Yes | `null` | Parent call (transfers) |
| `alternative_number` | `text` | Yes | `"7135428022"` | Alt number (digits) |
| `contact_number` | `text` | Yes | `"+17135428022"` | Contact primary number |
| `extended_lookup_on` | `boolean` | Yes | `true` | Caller lookup enabled |
| `agent_insights` | `boolean` | Yes | `false` | AI insights enabled |

#### Search/Filter Parameters (`POST /calls/search.json`)

| Parameter | Type | Description |
|---|---|---|
| `caller_number` | string | Filter by caller (E.164) |
| `tracking_number_id` | integer | Filter by tracking number |
| `direction` | string | `"inbound"` or `"outbound"` |
| `status` | string | `"answered"`, `"no answer"`, `"completed"` |
| `start_date` | string | `YYYY-MM-DD` — **key for incremental sync** |
| `end_date` | string | `YYYY-MM-DD` — **key for incremental sync** |
| `per_page` | integer | Results per page |
| `page` | integer | Page number |

#### Status Values

| Value | Meaning |
|---|---|
| `"answered"` | Answered by agent |
| `"no answer"` | Not answered |
| `"in progress"` | Currently active |
| `"completed"` | Call ended |
| `"voicemail"` | Went to voicemail |

---

### 2. Agents

**Endpoint:** `GET /agents`
**Volume:** Low (~42 agents) — full refresh each sync
**Sync Strategy:** Full replacement on each run

| Field | Postgres Type | Nullable | Example |
|---|---|---|---|
| `id` | `text` PRIMARY KEY | No | `"USR3D5B8BCC62EAEF9F47E7A24DE5992270"` |
| `uid` | `integer` | No | `584814` |
| `name` | `text` | No | `"Katy Weintritt"` |
| `email` | `text` | No | `"katyweintritt@natran.com"` |
| `pic_url` | `text` | Yes | `null` |

#### Additional Agent Endpoints

| Endpoint | Description |
|---|---|
| `GET /agents/{agent_id}/phone_status` | Agent availability status |
| `GET /agents/by_status?status={status}` | Filter agents by status |

---

### 3. Tracking Numbers

**Endpoint:** `GET /numbers` (inferred from API guide)
**Volume:** Low — full refresh each sync
**Sync Strategy:** Full replacement

| Field | Postgres Type | Nullable | Example |
|---|---|---|---|
| `id` | `text` PRIMARY KEY | No | `"TPNC3C4B23C..."` |
| `filter_id` | `integer` | Yes | `67333` |
| `name` | `text` | Yes | `"Customer Care - Houston"` |
| `active` | `boolean` | No | `true` |
| `status` | `text` | No | `"active"` |
| `account_id` | `text` | No | `"448519"` |
| `number` | `text` | No | `"+17139001994"` |
| `country_code` | `text` | Yes | `"1"` |
| `formatted` | `text` | Yes | `"(713) 900-1994"` |
| `routing` | `text` | Yes | `"simultaneous"` |
| `purchased_time` | `timestamptz` | Yes | `"2016-08-09T16:09:32Z"` |
| `source_id` | `text` | Yes | FK → tracking_sources |
| `source_name` | `text` | Yes | Source name (denormalized) |

#### Known Tracking Numbers (from live data)

| Label | Number | `tracking_number_id` |
|---|---|---|
| Customer Care - Houston | `+17139001994` | `4280493` |
| Houston Collection Line | `+18322677626` | `4277799` |
| Human Resources - Houston | `+18324042235` | `4277805` |

---

### 4. Tracking Sources

**Endpoint:** `GET /sources` (inferred) or embedded in tracking number/call data
**Volume:** Low — full refresh each sync
**Sync Strategy:** Full replacement

| Field | Postgres Type | Nullable | Example |
|---|---|---|---|
| `id` | `text` PRIMARY KEY | No | `"TSOF6FC2D..."` |
| `name` | `text` | No | `"Google Adwords"` |
| `account_id` | `integer` | No | `448519` |
| `referring_url` | `text` | Yes | `""` |
| `not_referrer_url` | `text` | Yes | `null` |
| `landing_url` | `text` | Yes | `"gclid=.+"` |
| `not_landing_url` | `text` | Yes | `null` |
| `position` | `integer` | Yes | `1` |
| `online` | `boolean` | No | `true` |
| `crm_tag` | `text` | Yes | `""` |
| `geo_mode` | `text` | Yes | `"off"` |

---

### 5. Contact Lists & Contacts

**Endpoint:** `GET /lists` and `GET /lists/{contact_list_id}`
**Volume:** Low-Medium
**Sync Strategy:** Full refresh periodically

| Field | Postgres Type | Nullable | Example |
|---|---|---|---|
| `id` | `text` PRIMARY KEY | No | Contact list ID |
| `name` | `text` | No | List name |
| `account_id` | `integer` | No | Account identifier |

> **Note:** Individual contacts are primarily surfaced through call/activity data (caller_number, name, email, etc.). Contact list management is more of a CRM feature. For analytics, call-level contact data is sufficient.

---

### 6. Text Messages (SMS/MMS)

**Endpoint:** Activities endpoint covers SMS — filter by activity type
**Volume:** Medium
**Sync Strategy:** Incremental via date filters (same as calls)

Text messages appear in the activities/calls stream with different fields:

| Field | Postgres Type | Nullable | Example |
|---|---|---|---|
| `id` | `bigint` PRIMARY KEY | No | Activity ID |
| `account_id` | `integer` | No | `448519` |
| `direction` | `text` | No | `"inbound"` or `"outbound"` |
| `caller_number` | `text` | Yes | Sender number |
| `tracking_number` | `text` | Yes | Receiving number |
| `tracking_label` | `text` | Yes | Label |
| `called_at` | `timestamptz` | No | Timestamp |
| `unix_time` | `bigint` | No | Unix timestamp |
| `agent_id` | `text` | Yes | Assigned agent |
| `tag_list` | `text[]` | Yes | Tags |

> **Note:** SMS data shares the same activity stream as calls. The `status` and presence/absence of call-specific fields (talk_time, ring_time) differentiates them.

---

### 7. Form Submissions (FormReactor)

**Endpoint:** `POST /lead_reactors/{lead_reactor_id}/tasks` (submit), activities stream (query)
**Volume:** Low-Medium
**Sync Strategy:** Incremental via date filters in activities stream

Form submissions also appear in the activities stream. Key fields:

| Field | Postgres Type | Nullable | Description |
|---|---|---|---|
| `id` | `bigint` PRIMARY KEY | No | Activity ID |
| `account_id` | `integer` | No | Account ID |
| `name` | `text` | Yes | Submitter name |
| `email` | `text` | Yes | Submitter email |
| `caller_number` | `text` | Yes | Phone if provided |
| `source` | `text` | Yes | Marketing source |
| `called_at` | `timestamptz` | No | Submission timestamp |
| `custom_fields` | `jsonb` | Yes | Form field data (varies) |
| `tag_list` | `text[]` | Yes | Tags |

---

### 8. Call Settings / Queues

**Endpoint:** `GET /call_settings`
**Volume:** Very Low
**Sync Strategy:** Full refresh

| Field | Postgres Type | Nullable | Example |
|---|---|---|---|
| `id` | `text` PRIMARY KEY | No | `"NCF5B75DB2..."` |
| `name` | `text` | No | `"Account Level"` |
| `default` | `boolean` | No | `true` |
| `transcription` | `boolean` | No | `true` |
| `inbound_recordings_on` | `boolean` | No | `true` |
| `outbound_recording_on` | `boolean` | No | `true` |
| `spam_blocking` | `boolean` | No | `true` |
| `whisper_on` | `boolean` | No | `false` |
| `callerid_enabled` | `boolean` | No | `true` |
| `send_sms_to_callers` | `boolean` | No | `false` |
| `premium_callerid_enabled` | `boolean` | No | `false` |

---

### 9. Tags

**Tags are not a standalone entity** — they are arrays attached to calls/activities.

**Source:** `tag_list` field on each call record (array of strings)

For analytics, we extract unique tags into a junction table:

| Field | Postgres Type | Description |
|---|---|---|
| `call_id` | `bigint` FK → calls | Call this tag belongs to |
| `tag` | `text` | Tag value |

#### Known Tag Patterns

| Pattern | Example | Use |
|---|---|---|
| Department | `"customer-care-dept"`, `"billing-dept"` | Department assignment |
| Status | `"missed-call"`, `"first-time-caller"` | Call classification |
| Access Control | `"ac:shared-service"` | Access control groups |
| Automation | `"last-contacted-30"`, `"trace2"` | Automation triggers |
| Queue | `"customer-care-queue"` | Queue identification |

---

### 10. Sales Records

**Endpoint:** `GET /calls/{call_id}/sale` (per call)
**Volume:** Low
**Sync Strategy:** Only fetch for calls with known sales; batch via call iteration

| Field | Postgres Type | Nullable | Description |
|---|---|---|---|
| `call_id` | `bigint` FK → calls | Associated call |
| `amount` | `numeric` | Yes | Sale amount |
| `status` | `text` | Yes | Sale status |

> **Note:** Sales records are per-call. Not all calls have sales. We can check for sales during call sync or as a separate pass.

---

## Nested / Embedded Objects

These are arrays/objects within the call record that should be flattened into separate tables.

### Call Path (Routing Steps)

A call's `call_path` array shows every routing hop.

**Proposed Table:** `call_routing_steps`

| Field | Postgres Type | Nullable | Example |
|---|---|---|---|
| `id` | `serial` PRIMARY KEY | No | Auto-generated |
| `call_id` | `bigint` FK → calls | No | Parent call |
| `step_order` | `integer` | No | 0, 1, 2... |
| `route_name` | `text` | Yes | `"Customer Care"` |
| `route_id` | `text` | Yes | `"CQU182BC..."` |
| `route_type` | `text` | Yes | `"CallQueue"` |
| `started_at` | `timestamptz` | Yes | `"2026-03-17T13:36:18Z"` |

#### Route Type Values

| Value | Description |
|---|---|
| `"ConditionalRouter"` | Smart routing entry point |
| `"RoutingRule"` | Individual routing rule |
| `"VoiceMenu"` | IVR menu |
| `"VoiceMenuItem"` | IVR option selected |
| `"CallQueue"` | **Queue — key for queue analytics** |

### Call Legs

`legs` array contains individual call segments:

**Proposed Table:** `call_legs`

| Field | Postgres Type | Nullable | Description |
|---|---|---|---|
| `id` | `serial` PRIMARY KEY | No | Auto-generated |
| `call_id` | `bigint` FK → calls | No | Parent call |
| `leg_order` | `integer` | No | Sequence position |
| `started_at` | `timestamptz` | Yes | Leg start time |
| `end_at` | `timestamptz` | Yes | Leg end time |
| `duration` | `integer` | Yes | Leg duration (seconds) |

### Google Analytics Data

`ga` object on calls:

**Flattened into calls table:**

| Field | Postgres Type | Description |
|---|---|---|
| `ga_cid` | `text` | Google Analytics Client ID |
| `ga_ga4` | `text` | GA4 measurement |

### Paid Media Data

`paid` object on calls:

**Flattened into calls table:**

| Field | Postgres Type | Description |
|---|---|---|
| `paid_source` | `text` | Paid traffic source |
| `paid_medium` | `text` | Paid traffic medium |

---

## Entity Relationships

```
┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│  tracking_sources│     │ tracking_numbers │     │     agents       │
│  (source_id)     │     │ (tn_id)          │     │ (agent_id USR...)│
└────────┬─────────┘     └────────┬─────────┘     └────────┬─────────┘
         │                        │                         │
         │ source_id              │ tracking_number_id      │ agent_id
         │                        │                         │
         ▼                        ▼                         ▼
┌────────────────────────────────────────────────────────────────────┐
│                         calls (activities)                         │
│  id | caller_number | direction | status | duration | called_at   │
│  source_id | tracking_number_id | agent_id | tag_list | ...       │
└────────┬──────────────┬────────────────────┬──────────────────────┘
         │              │                    │
         ▼              ▼                    ▼
┌─────────────┐ ┌───────────────┐  ┌──────────────┐
│  call_tags  │ │ call_routing  │  │  call_legs   │
│ (call_id,   │ │ _steps        │  │ (call_id,    │
│  tag)       │ │ (call_id,     │  │  started_at, │
│             │ │  route_type,  │  │  end_at)     │
└─────────────┘ │  route_name)  │  └──────────────┘
                └───────────────┘

                ┌──────────────────┐
                │  call_settings   │
                │ (queues/config)  │
                └──────────────────┘

                ┌──────────────────┐
                │   sales_records  │
                │ (call_id, amount)│
                └──────────────────┘
```

---

## Pagination & Rate Limits

| Aspect | Detail |
|---|---|
| **Rate limit** | 10 req/sec — must throttle requests |
| **Pagination** | `per_page` (max ~250) + `page` numbering |
| **Total count** | Response includes `total_entries` or similar |
| **Strategy** | Fetch pages with 100ms delay between requests |
| **Estimated calls** | ~100-500 calls/day → ~3,000-15,000/month |

---

## Incremental Sync Strategy

### Watermark Approach

```
1. Read last_watermark (unix_time) from sync_state table
2. POST /calls/search.json with:
   - start_date = watermark date (YYYY-MM-DD)
   - end_date = today
   - per_page = 100
   - page = 1..N
3. UPSERT each call into Supabase
4. Extract tags → UPSERT into call_tags
5. Extract call_path → UPSERT into call_routing_steps
6. Update watermark = max(unix_time) from batch
7. Full refresh dimension tables (agents, tracking numbers, sources)
```

### Frequency Recommendation

| Table | Sync Frequency | Method |
|---|---|---|
| `calls` | Every 15 minutes | Incremental (date watermark) |
| `call_tags` | With calls | Extract from call.tag_list |
| `call_routing_steps` | With calls | Extract from call.call_path |
| `call_legs` | With calls | Extract from call.legs |
| `agents` | Every 6 hours | Full refresh |
| `tracking_numbers` | Every 6 hours | Full refresh |
| `tracking_sources` | Every 6 hours | Full refresh |
| `call_settings` | Daily | Full refresh |

---

## Analytics Value Assessment

### High-Value Metrics Enabled by This Data

| Metric | Source Fields | Business Value |
|---|---|---|
| **Call Volume by Hour/Day/Month** | `called_at`, `hour`, `day`, `month` | Staffing optimization |
| **Answer Rate** | `status`, `direction` | Service quality |
| **Average Handle Time** | `talk_time`, `duration` | Efficiency |
| **First-Time Caller Rate** | `is_new_caller` | Lead generation |
| **Agent Performance** | `agent_id`, `talk_time`, `status` | Performance reviews |
| **Queue Wait Times** | `wait_time`, `ring_time` | Customer experience |
| **Geographic Distribution** | `city`, `state`, `country`, `lat/long` | Market analysis |
| **Source Attribution** | `source`, `paid_source`, `paid_medium` | Marketing ROI |
| **Missed Call Analysis** | `status="no answer"`, `hour`, `day` | Revenue recovery |
| **Transfer Rate** | `parent_id`, `transfers` | Process efficiency |
| **Tag-Based Categorization** | `tag_list` / `call_tags` | Department analytics |
| **Carrier Analysis** | `carrier` | Fraud/spam detection |

### Power BI Dashboard Ideas

1. **Call Center Overview** — Volume, answer rate, avg wait time (real-time-ish)
2. **Agent Scorecard** — Calls handled, talk time, answer rate per agent
3. **Marketing Attribution** — Calls by source, first-time callers by source
4. **Geographic Heatmap** — Call volume by city/state, lat/long mapping
5. **Hourly Patterns** — Call distribution, missed calls by hour
6. **Queue Performance** — Wait times, abandonment by queue
7. **Trend Analysis** — Week-over-week, month-over-month comparisons

---

## Appendix: API Endpoints Summary

| # | Method | Path | Entity | Sync Use |
|---|---|---|---|---|
| 1 | `GET` | `/calls` | Calls | List calls (basic) |
| 2 | `POST` | `/calls/search.json` | Calls | **Primary sync endpoint** |
| 3 | `GET` | `/calls/{id}` | Call Detail | Individual call detail |
| 4 | `GET` | `/calls/{id}/transcription.json` | Transcription | Optional — future |
| 5 | `GET` | `/calls/{id}/sale` | Sales | Sales data per call |
| 6 | `GET` | `/agents` | Agents | **Dimension table sync** |
| 7 | `GET` | `/call_settings` | Queues | **Dimension table sync** |
| 8 | `GET` | `/numbers` | Tracking Numbers | **Dimension table sync** (inferred) |
| 9 | `GET` | `/sources` | Sources | **Dimension table sync** (inferred) |
| 10 | `GET` | `/lists` | Contact Lists | Optional |
| 11 | `GET` | `/do_not_calls` | DNC List | Optional |
| 12 | `POST` | `/authentication` | Auth | Connection test |

---

## Appendix B: Complete Postgres DDL Reference (Supabase Schema)

> Merged from the original `ctm_schema_discovery.md` (April 2026). Where the per-entity Field Schema sections above focus on analytics usage, this appendix lists every column actually created in Supabase, including SMS/MMS-specific fields and JSONB block columns that don't surface in the analytical tables. Use this as the lookup when writing or reviewing migrations.

### Fact Table: `ctm_activities` (exhaustive column list)

*(Sourced from `/calls.json`. We discovered that CTM stores **SMS messages** in the exact same `calls` payload — SMS rows have `direction` like `"msg_outbound"` and carry `message_id` + `message_body`. Heavily nested objects like `salesforce`, `ga`, `spam` are stored natively as JSONB — Power BI's Power Query can expand JSON columns inline.)*

| Column | PostgreSQL Type | CTM Field / Description |
|---|---|---|
| `id` | `BIGINT PRIMARY KEY` | `id` (Unique Call/Text ID) |
| `sid` | `VARCHAR` | `sid` (Twilio/Carrier SID) |
| `account_id` | `BIGINT` | `account_id` |
| `parent_id` | `VARCHAR` | `parent_id` (If part of a thread / transfer) |
| `name` | `VARCHAR` | `name` (Caller Name) |
| `cnam` | `VARCHAR` | `cnam` (Carrier Caller ID Name) |
| `email` | `VARCHAR` | `email` (Caller Email) |
| `contact_number` | `VARCHAR` | `contact_number` |
| `caller_number` | `VARCHAR(20)` | `caller_number` (+E164 Format) |
| `caller_number_format` | `VARCHAR` | `caller_number_format` (e.g. (713) 542...) |
| `caller_number_bare` | `VARCHAR` | `caller_number_bare` (Continuous digits) |
| `alternative_number` | `VARCHAR` | `alternative_number` |
| `tracking_number_id` | `BIGINT` | `tracking_number_id` |
| `tracking_number_sid` | `VARCHAR` | `tracking_number_sid` |
| `tracking_number` | `VARCHAR` | `tracking_number` (+E164 Format) |
| `tracking_number_format` | `VARCHAR` | `tracking_number_format` |
| `tracking_label` | `VARCHAR` | `tracking_label` (e.g. "Inside Sales - Austin") |
| `direction` | `VARCHAR` | `direction` (`inbound`, `outbound`, `msg_outbound`) |
| `status` | `VARCHAR` | `status` (`answered`, `in progress`, `delivered`) |
| `call_status` | `VARCHAR` | `call_status` |
| `dial_status` | `VARCHAR` | `dial_status` |
| `duration` | `INT` | `duration` (Total duration in seconds) |
| `talk_time` | `INT` | `talk_time` (Actual speaking time) |
| `ring_time` | `INT` | `ring_time` |
| `hold_time` | `INT` | `hold_time` |
| `wait_time` | `INT` | `wait_time` |
| `left_talk_time` | `INT` | `left_talk_time` |
| `right_talk_time` | `INT` | `right_talk_time` |
| `is_new_caller` | `BOOLEAN` | `is_new_caller` (First time caller footprint) |
| `visitor` | `BOOLEAN` | `visitor` (Matched to web visitor?) |
| `visitor_sid` | `VARCHAR` | `visitor_sid` |
| `source` | `VARCHAR` | `source` (Marketing Source Name) |
| `source_id` | `BIGINT` | `source_id` (FK to `ctm_sources.filter_id`) |
| `source_sid` | `VARCHAR` | `source_sid` |
| `tgid` | `BIGINT` | `tgid` (Tag Group ID) |
| `agent_id` | `VARCHAR` | `agent_id` (Assigned Agent ID FK) |
| `likelihood` | `FLOAT` | `likelihood` (Conversion Probability algorithm) |
| `agent_insights` | `BOOLEAN` | `agent_insights` |
| `extended_lookup_on` | `BOOLEAN` | `extended_lookup_on` |
| `called_at` | `VARCHAR` | `called_at` (String format timestamp) |
| `unix_time` | `BIGINT` | `unix_time` (The primary query cursor) |
| `called_at_utc` | `TIMESTAMPTZ NOT NULL` | Converted from `unix_time`. **In APS this is the partition key.** |
| `indexed_at` | `FLOAT` | `indexed_at` (When row was processed by CTM) |
| `api_timestamp` | `TIMESTAMPTZ` | `@timestamp` |
| `day` | `VARCHAR` | `day` (e.g., "Friday") |
| `month` | `VARCHAR` | `month` (e.g., "April") |
| `hour` | `VARCHAR` | `hour` (e.g., "01PM") |
| `street` | `VARCHAR` | `street` |
| `city` | `VARCHAR` | `city` |
| `state` | `VARCHAR` | `state` |
| `country` | `VARCHAR` | `country` |
| `postal_code` | `VARCHAR` | `postal_code` |
| `latitude` | `FLOAT` | `latitude` |
| `longitude` | `FLOAT` | `longitude` |
| `carrier` | `VARCHAR` | `carrier` (e.g., Verizon Wireless) |
| `excluded` | `BOOLEAN` | `excluded` (Hidden/Archived) |
| `redacted` | `BOOLEAN` | `redacted` (Privacy removed elements) |
| `billed_amount` | `FLOAT` | `billed_amount` (Direct carrier costs) |
| `billed_at` | `TIMESTAMPTZ` | `billed_at` |
| `message_id` | `VARCHAR` | `message_id` (If SMS) |
| `message_body` | `TEXT` | `message_body` (If SMS) |
| `sms_error_code` | `VARCHAR` | `sms_error_code` |
| `tags` | `TEXT[]` | `tag_list` |
| `notes` | `TEXT` | `notes` |
| `search` | `VARCHAR` | `search` (Keywords searched context) |
| `referrer` | `VARCHAR` | `referrer` (Referring URL context) |
| `location` | `VARCHAR` | `location` |
| `audio` | `VARCHAR` | `audio` (URL link to call recording) |
| `is_s3_link` | `BOOLEAN` | `is_s3_link` |
| `chat_status` | `VARCHAR` | Chat session state |
| `chat_type` | `VARCHAR` | Chat type/channel |
| `chat_agent_messages` | `INT` | Count of agent messages in chat |
| `chat_user_messages` | `INT` | Count of user messages in chat |
| `chat_messages` | `JSONB` | Full array of chat/SMS message objects |
| `form_data` | `JSONB` | Form submission payload |
| `spam_data` | `JSONB` | `spam` Object (e.g. `{"risk":"low", "score":0}`) |
| `ga_data` | `JSONB` | `ga` Object (`cid`, `ga4`) |
| `paid_data` | `JSONB` | `paid` Object (`source`, `medium`) |
| `salesforce_data` | `JSONB` | `salesforce` block |
| `custom_fields` | `JSONB` | `custom_fields` (drives auto-discovered `cf_*` columns on flat table) |
| `inbound_rate_center` | `JSONB` | `inbound_rate_center` block |
| `duration_period` | `JSONB` | `duration_period` block (`gte`, `lte`) |
| `message_media` | `JSONB` | `message_media` (Array stored as JSONB for MMS) |
| `transfers` | `JSONB` | Transfer events |
| `legs` | `JSONB` | Call legs (each ring/connect step) |
| `callbacks` | `JSONB` | Scheduled callbacks |
| `emails_data` | `JSONB` | Related emails |
| `spotted` | `JSONB` | Spotted (keyword/transcript hits) |
| `geo` | `JSONB` | Full geo block |
| `call_path` | `JSONB` | Routing path (also normalized into `ctm_call_paths`) |
| `raw` | `JSONB` | **APS-only safety net** — full unmodified CTM response. Use for any field that doesn't yet have a typed column. |
| `account_name` | `TEXT GENERATED ALWAYS AS … STORED` | Computed from `account_id` (Natran/APS/Unknown) |

> *Note:* Nested arrays like `callbacks`, `emails`, `spotted`, `transfers`, `legs` are stored natively as JSONB so no data loss occurs. They can be normalized into dedicated tables later if/when query patterns demand it.

### Dimension Table: `ctm_agents`

| Column | PostgreSQL Type | CTM Field |
|---|---|---|
| `id` | `VARCHAR PRIMARY KEY` | `id` |
| `uid` | `INT` | `uid` (numeric user id — join key to `ctm_user_group_members.user_id`) |
| `name` | `VARCHAR` | `name` |
| `email` | `VARCHAR` | `email` |
| `pic_url` | `VARCHAR` | `pic_url` |
| `account_id` | `BIGINT` | (added post-MVP for multi-account separation) |
| `account_name` | `TEXT GENERATED ALWAYS AS … STORED` | Computed from `account_id` |

### Dimension Table: `ctm_sources`

| Column | PostgreSQL Type | CTM Field |
|---|---|---|
| `id` | `VARCHAR PRIMARY KEY` | `id` |
| `filter_id` | `BIGINT` | `filter_id` (the value joined from `ctm_activities.source_id`) |
| `name` | `VARCHAR` | `name` |
| `online` | `BOOLEAN` | `online` |
| `geo_mode` | `VARCHAR` | `geo_mode` |
| `position` | `INT` | `position` |
| `account_id` | `BIGINT` | (added post-MVP) |
| `account_name` | `TEXT GENERATED ALWAYS AS … STORED` | Computed |

### Dimension Table: `ctm_call_settings`

| Column | PostgreSQL Type | CTM Field |
|---|---|---|
| `id` | `VARCHAR PRIMARY KEY` | `id` |
| `name` | `VARCHAR` | `name` |
| `inbound_recordings` | `BOOLEAN` | `inbound_recordings_on` |
| `spam_blocking` | `BOOLEAN` | `spam_blocking` |
| `transcription` | `BOOLEAN` | `transcription` |
| `account_id` | `BIGINT` | (added post-MVP) |
| `account_name` | `TEXT GENERATED ALWAYS AS … STORED` | Computed |

### Routing Table: `ctm_call_paths`

| Column | PostgreSQL Type | CTM Field |
|---|---|---|
| `path_id` | `UUID PRIMARY KEY DEFAULT gen_random_uuid()` | *(Generated)* |
| `call_id` | `BIGINT NOT NULL` | Parent `id` (no FK on APS because parent table is partitioned — referential integrity is app-side: edge function DELETEs paths by `call_id` before re-INSERT) |
| `account_id` | `BIGINT NOT NULL` | Account isolation |
| `account_name` | `TEXT GENERATED ALWAYS AS … STORED` | Computed |
| `route_name` | `VARCHAR` | `route_name` |
| `route_id` | `VARCHAR` | `route_id` |
| `route_type` | `VARCHAR` | `route_type` |
| `started_at` | `TIMESTAMPTZ` | `started_at` |

### Dimension Tables: `ctm_user_groups` / `ctm_user_group_members`

Added 2026-05-07 (see Section 8 below or [05_Supabase_MCP_Operations_Guide.md](05_Supabase_MCP_Operations_Guide.md)).

| `ctm_user_groups` | Type | Notes |
|---|---|---|
| `id` | `BIGINT PRIMARY KEY` | CTM group id |
| `account_id` | `BIGINT NOT NULL` | |
| `name` | `VARCHAR` | |
| `created_at` / `updated_at` | `TIMESTAMPTZ` | |
| `raw_data` | `JSONB` | Full response (groups have arbitrary settings) |
| `synced_at` | `TIMESTAMPTZ DEFAULT NOW()` | |

| `ctm_user_group_members` | Type | Notes |
|---|---|---|
| `group_id` | `BIGINT NOT NULL REFERENCES ctm_user_groups(id) ON DELETE CASCADE` | |
| `user_id` | `BIGINT NOT NULL` | **Joins to `ctm_agents.uid`, not `ctm_agents.id`.** |
| `account_id` | `BIGINT NOT NULL` | |
| PK | `(group_id, user_id)` | |

### Sync Metadata Table

| `sync_metadata` | Type | Purpose |
|---|---|---|
| `table_name` | `VARCHAR PRIMARY KEY` | e.g. `ctm_activities_APS`, `ctm_agents_APS` |
| `last_sync_at` | `TIMESTAMPTZ` | Triggers the 60-min dim-refresh check in edge function |
| `last_unix_time` | `BIGINT` | (Reserved — cursor logic actually reads `MAX(unix_time) FROM ctm_activities`) |
| `rows_synced_last_run` | `INT` | |
| `total_rows_synced` | `BIGINT DEFAULT 0` | |
| `last_run_status` | `VARCHAR` | `success` / `warning` / `error` |
| `last_run_error` | `TEXT` | |
| `updated_at` | `TIMESTAMPTZ DEFAULT NOW()` | |
