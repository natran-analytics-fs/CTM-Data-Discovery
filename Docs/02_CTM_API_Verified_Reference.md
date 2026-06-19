# CTM API Reference — Verified from Live Account

All field names, endpoint params, and IDs below were confirmed against the live CTM account.

---

## Authentication

- **Type:** HTTP Basic Auth
- **Access Key:** stored separately (do not commit to files)
- **Secret Key:** stored separately (regenerate after sharing)
- **Account ID:** `448519`
- **Base URL:** `https://api.calltrackingmetrics.com/api/v1/accounts/448519/`
- **Rate Limit:** 10 requests/second

---

## Confirmed Activity (Call) Object Fields

From a live `GET /calls?per_page=1` response:

| Field | Type | Example | Notes |
|---|---|---|---|
| `id` | integer | `4090831682` | Call ID — used in all call-specific endpoints |
| `account_id` | integer | `448519` | Account identifier |
| `caller_number` | string | `"+17135428022"` | E.164 format |
| `caller_number_format` | string | `"(713) 542-8022"` | Human-readable format |
| `caller_number_bare` | string | `"7135428022"` | Digits only |
| `tracking_number_id` | integer | `4280493` | The tracking number that received the call |
| `tracking_number` | string | `"+17139001994"` | Tracking number in E.164 |
| `tracking_label` | string | `"Customer Care - Houston"` | Human-readable tracking number name |
| `direction` | string | `"inbound"` | `"inbound"` or `"outbound"` |
| `status` | string | `"answered"` | See status values below |
| `call_status` | string | `"in progress"` | More granular — see below |
| `dial_status` | string | `"ringing"` | Real-time dial state |
| `talk_time` | integer | `0` | Seconds of actual conversation |
| `ring_time` | integer | `12` | Seconds spent ringing |
| `hold_time` | integer | `0` | Seconds on hold |
| `wait_time` | integer | `0` | Seconds waiting in queue |
| `duration` | integer | `12` | Total call duration in seconds |
| `called_at` | string | `"2026-03-17 01:36 PM -05:00"` | Human-readable timestamp |
| `unix_time` | integer | `1773772560` | Unix timestamp |
| `tag_list` | array | `["customer-care-dept", "ac:shared-service"]` | Array of tag strings |
| `call_path` | array | See below | Routing steps the call took |
| `custom_fields` | object | `{}` | Account-specific custom fields |
| `name` | string | `"Mei Wong"` | Caller name (from CNAM or contact) |
| `cnam` | string | `"DANIEL WONG"` | Carrier-provided caller ID name |
| `email` | string | `"meicwong2012@gmail.com"` | Caller email if on file |
| `city` | string | `"Missouri City"` | Caller city |
| `state` | string | `"TX"` | Caller state (2-letter) |
| `country` | string | `"US"` | Caller country |
| `carrier` | string | `"Verizon Wireless"` | Caller's phone carrier |
| `is_new_caller` | boolean | `false` | First-time caller flag |
| `source` | string | `"Not Assigned"` | Marketing source |
| `source_id` | integer | `1861168` | Source ID |
| `tgid` | integer | `7498170` | Tag group ID |
| `agent_id` | string | `"USRC30FF30726A9F646F3DA46FD75569918"` | Assigned agent's ID (USR format) |
| `agent` | object | `{name, email, id}` | Assigned agent details — see Agent Object below |
| `left_talk_time` | integer | `0` | Left channel talk time in seconds |
| `right_talk_time` | integer | `0` | Right channel talk time in seconds |
| `legs` | array | `[{started_at, end_at, ...}]` | Individual call legs |
| `transfers` | array | `[]` | Transfer history |
| `spotted` | array | `[]` | Keyword spotting results |
| `callbacks` | array | `[]` | Callback records |
| `salesforce` | object | `{}` | Salesforce integration data |
| `ga` | object | `{cid, ga4}` | Google Analytics data |
| `paid` | object | `{source, medium}` | Paid source/medium data |
| `visitor` | boolean | `false` | Whether caller is a tracked website visitor |
| `visitor_sid` | string | `""` | Visitor session ID |
| `excluded` | boolean | `false` | Whether call is excluded from reporting |
| `redacted` | boolean | `false` | Whether call has been redacted |
| `extended_lookup_on` | boolean | `true` | Whether extended caller lookup is enabled |
| `agent_insights` | boolean | `false` | Whether agent insights are enabled |
| `likelihood` | null/float | `null` | Conversion likelihood score |
| `notes` | string | `""` | Notes on the call |
| `latitude` | float/null | `29.3305` | Caller location latitude |
| `longitude` | float/null | `-94.8002` | Caller location longitude |
| `day` | string | `"Tuesday"` | Day of week call occurred |
| `month` | string | `"March"` | Month call occurred |
| `hour` | string | `"01PM"` | Hour call occurred |
| `sid` | string | `"CAd5cb34da..."` | Twilio call SID |
| `indexed_at` | float | `1773772579.06` | Unix timestamp when call was indexed |
| `parent_id` | null/int | `null` | Parent call ID (for transferred calls) |
| `alternative_number` | string | `"7135428022"` | Alternative caller number (digits only) |
| `contact_number` | string | `"+17135428022"` | Contact's primary number |
| `caller_number_split` | array | `["1","713","542","8022"]` | Caller number split into parts |

---

## Agent Object (Confirmed from Live API)

When an agent is assigned, `activity.agent` contains:
```json
{
  "name": "Cynthia Rae-Castro",
  "email": "cynthiaraecastro@natran.com",
  "id": "USRC30FF30726A9F646F3DA46FD75569918"
}
```
`activity.agent_id` is the same ID as `activity.agent.id`.

Agent IDs use the format `USRxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`.

---

## Agent List Fields (Confirmed from Live API)

From `GET /agents`:
```json
{
  "id": "USR3D5B8BCC62EAEF9F47E7A24DE5992270",
  "uid": 584814,
  "name": "Katy Weintritt",
  "email": "katyweintritt@natran.com",
  "pic_url": null
}
```
Total agents in account: **42**

---

## Call Settings Object Fields (Confirmed from Live API)

From `GET /call_settings`:
```json
{
  "id": "NCF5B75DB2863BDEA0FFB676402381E6FA09C881FE770EB8C1A73DE2DF301FA424D",
  "name": "Account Level",
  "default": true,
  "transcription": true,
  "inbound_recordings_on": true,
  "outbound_recording_on": true,
  "spam_blocking": true,
  "whisper_on": false,
  "callerid_enabled": true,
  "send_sms_to_callers": false,
  "premium_callerid_enabled": false
}
```

---

## Lambda Runtime Environment

- **Runtime:** Node.js 18.x
- **Memory:** 256MB
- **Timeout:** 15 seconds max
- **Entry point:** `exports.handler = async function(event, context)`

---

## Call Status Values (Confirmed)

| `status` value | Meaning |
|---|---|
| `"answered"` | Call was answered by an agent ✅ |
| `"no answer"` | Call was not answered |
| `"in progress"` | Call is currently active |
| `"completed"` | Call ended (use `"answered"` to filter answered calls) |

> Use `status: "answered"` when filtering for calls handled by an agent.

---

## call_path Structure

`call_path` is an array of routing steps. Each step:

```json
{
  "route_name": "Customer Care",
  "route_id": "CQU182BC82C1063561E3D4FD9336D11AF5FF79130DCE752B44B",
  "route_type": "CallQueue",
  "started_at": "2026-03-17T13:36:18Z"
}
```

### route_type values seen in live data:

| `route_type` | Description |
|---|---|
| `"ConditionalRouter"` | Smart routing rule entry point |
| `"RoutingRule"` | Individual routing rule |
| `"VoiceMenu"` | IVR menu |
| `"VoiceMenuItem"` | IVR menu option selected |
| `"CallQueue"` | ✅ The actual queue — use this to get queue ID |

---

## Known Queue IDs

| Queue Name | route_id | Environment |
|---|---|---|
| Customer Care | `CQU182BC82C1063561E3D4FD9336D11AF5FF79130DCE752B44B` | Production |
| Customer Care | `CQU182BC82C1063561E3D4FD9336D11AF5F920C47E32FE75183` | Sandbox |

> To find other queue IDs: run a test call through that queue and check `call_path` for `route_type === "CallQueue"`.

---

## Known Tracking Numbers

| Label | Number | `tracking_number_id` |
|---|---|---|
| Customer Care - Houston | `+17139001994` | `4280493` |
| Houston Collection Line | `+18322677626` | `4277799` |
| Human Resources - Houston | `+18324042235` | `4277805` |

---

## Endpoints Reference

All paths are relative to `https://api.calltrackingmetrics.com/api/v1/accounts/{{account_id}}/`

### Authentication
| Method | Full URL | Description |
|---|---|---|
| `POST` | `https://api.calltrackingmetrics.com/api/v1/authentication` | Authenticate user |

### Access Control Groups
| Method | Path | Description |
|---|---|---|
| `GET` | `access_groups` | List all access groups |
| `GET` | `access_groups/{{access_group_id}}` | Get group details |
| `POST` | `access_groups` | Create or update group |
| `PATCH` | `access_groups/{{access_group_id}}` | Partial update |
| `DELETE` | `access_groups/{{access_group_id}}` | Delete group |

### Accounts
| Method | Path | Description |
|---|---|---|
| `GET` | `https://api.calltrackingmetrics.com/api/v1/accounts` | List all accounts |
| `GET` | `https://api.calltrackingmetrics.com/api/v1/accounts.json?names=1&all=1` | Get active account IDs and names |
| `GET` | `https://api.calltrackingmetrics.com/api/v1/accounts/{{account_id}}` | Get account info |
| `GET` | `https://api.calltrackingmetrics.com/api/v1/accounts/{{account_id}}/status` | Get account status |
| `POST` | `https://api.calltrackingmetrics.com/api/v1/accounts` | Create account (agency or customer billing) |
| `PUT` | `https://api.calltrackingmetrics.com/api/v1/accounts/{{account_id}}` | Update account |
| `DELETE` | `https://api.calltrackingmetrics.com/api/v1/accounts/{{account_id}}` | Cancel account |
| `POST` | `{{account_id}}/start` | Start account |
| `POST` | `{{account_id}}/stop` | Stop account |
| `POST` | `{{account_id}}/pause` | Pause account |
| `POST` | `{{account_id}}/resume` | Resume account |
| `GET` | `scripts` | Get tracking scripts |
| `GET` | `tracking_script_settings` | Get tracking script settings |
| `POST` | `tracking_script_settings` | Update tracking script settings |
| `POST` | `enable_automatic_redaction` | Enable automatic redaction |
| `POST` | `disable_automatic_redaction` | Disable automatic redaction |

### Agency
| Method | Path | Description |
|---|---|---|
| `GET` | `https://api.calltrackingmetrics.com/api/v1/agency` | Get agency information |

### Agents
| Method | Path | Description |
|---|---|---|
| `GET` | `agents` | List all agents |
| `GET` | `agents/{{agent_id}}/phone_status` | Get agent status |
| `GET` | `agents/by_status?status={{status}}` | Get agents by status |
| `POST` | `agents/{{agent_id}}/admin_update_status` | Admin update agent status |

### Call Settings (Queues / Routing)
| Method | Path | Description |
|---|---|---|
| `GET` | `call_settings` | List all call settings/queues |
| `GET` | `call_settings/{{call_setting_id}}` | Get specific queue config |
| `GET` | `call_settings/default` | Get default call settings |
| `PATCH` | `call_settings/{{call_setting_id}}/set_default` | Set as default |
| `GET` | `call_settings/{{call_setting_id}}/number_list` | Get numbers for a setting |
| `POST` | `call_settings` | Create new call setting |
| `PATCH` | `call_settings/{{call_setting_id}}` | Update call setting |
| `DELETE` | `call_settings/{{call_setting_id}}` | Delete call setting |

### Calls / Activities
| Method | Path | Description |
|---|---|---|
| `GET` | `calls` | List calls with optional filters |
| `POST` | `calls/search.json` | ✅ Search/filter calls (use this in Lambda) |
| `GET` | `calls/{{call_id}}` | Get a single call record |
| `POST` | `calls/{{call_id}}/modify` | Modify call details |
| `POST` | `calls/{{call_id}}/redact` | Redact call details |
| `GET` | `calls/{{call_id}}/transcription.json` | Get call transcription |
| `DELETE` | `calls/{{call_id}}/delete_call_recording` | Delete call recording |
| `DELETE` | `calls/{{call_id}}/delete_call_transcription` | Delete call transcription |
| `POST` | `calls/{{call_id}}/add_comment` | Add a comment |
| `POST` | `calls/{{call_id}}/update_comment` | Update a comment |
| `DELETE` | `calls/{{call_id}}/delete_comment` | Delete a comment |
| `GET` | `calls/{{call_id}}/sale` | Get sales record |
| `POST` | `calls/{{call_id}}/sale` | Create or edit sales record |
| `DELETE` | `calls/{{call_id}}/sale` | Delete sales record |
| `POST` | `calls/{{call_id}}/recording_start` | Start recording |
| `POST` | `calls/{{call_id}}/recording_stop` | Stop recording |
| `POST` | `calls/{{call_id}}/endcall` | End the call |
| `POST` | `calls/{{call_id}}/spam` | Mark as spam |
| `POST` | `calls/{{call_id}}/unspam` | Unmark as spam |
| `POST` | `calls/{{call_id}}/transfer` | Transfer to number (`route_to: number`) or agent (`route_to: agent_id`) |
| `PATCH` | `calls/{{call_id}}/tag?tag={{tag}}` | ✅ Add a tag (safe — won't overwrite others) |
| `DELETE` | `calls/{{call_id}}/tag?tag={{tag}}` | Remove a tag |
| `POST` | `calls/` | Start a new outbound phone call |
| `POST` | `assign_call?call_id={{call_id}}` | Assign agent to call |
| `DELETE` | `remove_call?call_id={{call_id}}` | Remove agent from call |
| `GET` | `calls/mapping` | Get call mapping |
| `GET` | `calls/blocked_numbers` | List blocked numbers |
| `POST` | `block_number` | Block a number |
| `POST` | `unblock_number` | Unblock a number |
| `POST` | `calls/{{call_id}}/block_call` | Block a specific call |
| `POST` | `calls/{{call_id}}/unblock_call` | Unblock a specific call |

### Contact Lists
| Method | Path | Description |
|---|---|---|
| `GET` | `lists` | List all contact lists |
| `GET` | `lists/{{contact_list_id}}` | Get contact list details |
| `POST` | `lists/` | Create new contact list |
| `PUT` | `lists/{{contact_list_id}}` | Update contact list |
| `DELETE` | `lists/{{contact_list_id}}` | Delete contact list |

### Do Not Call
| Method | Path | Description |
|---|---|---|
| `GET` | `do_not_calls` | Get Do Not Call list |
| `POST` | `do_not_calls` | Add number to Do Not Call list |
| `DELETE` | `do_not_calls/{{do_not_call_number}}` | Remove from Do Not Call list |

### Lead Reactors / Tasks
| Method | Path | Description |
|---|---|---|
| `POST` | `lead_reactors/{{lead_reactor_id}}/tasks` | Add a task |
| `PATCH` | `tasks/{{task_id}}` | Update a task |
| `DELETE` | `tasks/{{task_id}}` | Delete a task |
| `POST` | `lead_reactors?noupdate=1` | Bulk import |

---

## calls/search.json — Filter Parameters

Used as POST body in `context.ctm.api_post('calls/search.json', { ... })`:

| Parameter | Type | Example | Notes |
|---|---|---|---|
| `caller_number` | string | `"+17135428022"` | E.164 format |
| `tracking_number_id` | integer | `4280493` | Filter by tracking number/queue |
| `direction` | string | `"inbound"` | `"inbound"` or `"outbound"` |
| `status` | string | `"answered"` | See status values above |
| `start_date` | string | `"2026-02-17"` | YYYY-MM-DD format |
| `end_date` | string | `"2026-03-18"` | YYYY-MM-DD format |
| `per_page` | integer | `2` | Limit results — use `2` when checking if repeat |
| `page` | integer | `1` | Pagination |

---

## Tag Naming Conventions

From live `tag_list` arrays observed in this account:

- Tags use **lowercase with hyphens**: `"customer-care-dept"`, `"missed-call"`, `"first-time-caller"`
- Department tags: `"billing-dept"`, `"customer-care-dept"`
- Access control tags: `"ac:shared-service"`
- Automation tags: `"last-contacted-30"`, `"trace2"`, `"customer-care-queue"`

> When naming new tags, follow the lowercase-hyphen convention for consistency.

---

## Lambda Trigger Options

| Trigger | When it fires | Call status at that point |
|---|---|---|
| `Call Start` | When call first comes in | `in progress` |
| `Agent Assigned` | When an agent is assigned | `in progress` |
| `Call Answered` | When agent picks up | `in progress` |
| `Call End` | When call disconnects | `answered` or `no answer` |
| `Voicemail` | When caller leaves voicemail | `voicemail` |

> **Agent Assigned** is the recommended trigger when the tag needs to be present before the call ends.

---

## Important Implementation Notes

1. **`api_patch` always needs a body** — pass `{}` even if no data: `api_patch(path, {})`
2. **`context.done()` is required** — always call it at the end, especially for voice routing
3. **Ternary line breaks** — put `?` at end of line, not start, to avoid linter warnings
4. **Tag threshold depends on trigger:**
   - `Agent Assigned` → use `>= 1` (current call not in answered results)
   - `Call End` → use `> 1` (current call IS in answered results)
5. **`tag_list` is an array** in the API response — the `PATCH /tag` endpoint adds one tag at a time safely
