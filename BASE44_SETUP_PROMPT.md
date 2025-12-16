# Base44 Infrastructure Setup Prompt

## Overview
I need you to set up infrastructure in Base44 to receive, store, review, and display society events from University of Manchester Students' Union. An external Python scraper will send event data via HTTP POST requests to a webhook endpoint.

## Architecture Requirements

### 1. Webhook Endpoint (API)
Create a POST endpoint that receives event data from the external scraper.

**Endpoint Details:**
- **Path:** `/api/ingest-event` or `/webhook/instagram-events`
- **Method:** POST
- **Content-Type:** application/json
- **Authentication:** Optional API key header (for security)

**Expected Payload Format:**
```json
{
  "society_name": "UMSU Debating",
  "society_handle": "umsu_debating",
  "title": "Weekly Debate Night",
  "description": "Join us for an evening of lively debate on current topics. All skill levels welcome!",
  "start_time": "2025-11-30T18:00:00Z",
  "end_time": null,
  "location": "University Place, Room 2.1",
  "signup_url": "https://forms.gle/abc123",
  "image_url": "https://instagram.com/image.jpg",
  "instagram_post_url": "https://instagram.com/p/xyz",
  "raw_caption": "Full original Instagram caption text...",
  "status": "draft"
}
```

**Webhook Handler Logic:**
1. Validate incoming JSON payload
2. Create new row in `events` table (see schema below)
3. Set `status` to "draft" (all incoming events need review)
4. Set `created_at` to current timestamp
5. Return HTTP 200/201 with success message
6. Handle errors gracefully (return 400/500 with error details)

### 2. Database Table Schema

Create a table named `events` (or `society_events`) with the following fields:

| Field Name | Type | Required | Description |
|------------|------|----------|-------------|
| `id` | Auto-increment ID | Yes | Primary key |
| `society_name` | Text (200 chars) | Yes | Name of the society |
| `society_handle` | Text (100 chars) | Yes | Instagram handle (without @) |
| `title` | Text (200 chars) | Yes | Event title |
| `description` | Long Text | Yes | Event description |
| `start_time` | DateTime | Yes | Event start date/time (ISO 8601 format) |
| `end_time` | DateTime | No | Event end date/time (nullable) |
| `location` | Text (200 chars) | No | Event location (nullable) |
| `signup_url` | URL | No | Registration/signup link (nullable) |
| `image_url` | URL | Yes | Instagram image URL |
| `instagram_post_url` | URL | Yes | Link to original Instagram post |
| `raw_caption` | Long Text | Yes | Original Instagram caption for reference |
| `status` | Text (20 chars) | Yes | Values: "draft", "approved", "rejected" |
| `created_at` | DateTime | Yes | Auto-set on creation |
| `updated_at` | DateTime | Yes | Auto-update on modification |
| `approved_at` | DateTime | No | When event was approved (nullable) |
| `approved_by` | Text (100 chars) | No | Admin who approved (nullable) |

**Indexes:**
- Index on `status` for filtering
- Index on `start_time` for sorting upcoming events
- Index on `society_handle` for filtering by society

### 3. Admin Review Dashboard

Create an admin page called "Event Review" or "Pending Events" with:

**Page Components:**
1. **Filter Tabs/Buttons:**
   - "Pending" (status = "draft")
   - "Approved" (status = "approved")
   - "Rejected" (status = "rejected")
   - "All Events"

2. **Event List/Table:**
   - Display events in card or table format
   - Show for each event:
     - Thumbnail image (from `image_url`)
     - Event title
     - Society name
     - Start date/time (formatted nicely)
     - Location (if available)
     - Description preview (truncated)
     - Status badge

3. **Action Buttons for Each Event:**
   - **"Approve"** button:
     - Sets `status = "approved"`
     - Sets `approved_at = current timestamp`
     - Sets `approved_by = current user`
     - Updates `updated_at`
   - **"Reject"** button:
     - Sets `status = "rejected"`
     - Updates `updated_at`
     - Optionally: add rejection reason field
   - **"Edit"** button:
     - Opens edit form (modal or new page)
     - Allows editing: title, description, start_time, end_time, location, signup_url
     - After saving, can approve or keep as draft
   - **"View Original"** button:
     - Opens `instagram_post_url` in new tab

4. **Bulk Actions:**
   - Select multiple events
   - Bulk approve
   - Bulk reject

5. **Search/Filter:**
   - Search by society name
   - Filter by date range
   - Filter by society handle

### 4. Public Events Page

Create a public-facing events page that displays approved events.

**Page Components:**
1. **Event Feed/Grid:**
   - Display only events where:
     - `status = "approved"`
     - `start_time >= current date/time` (upcoming events only)
   - Sort by `start_time` ascending (soonest first)

2. **Event Card Display:**
   - Event image (from `image_url`)
   - Event title
   - Society name
   - Date and time (formatted: "Monday, 30th November 2025 at 6:00 PM")
   - Location (if available)
   - Description (full or truncated with "Read more")
   - "Sign Up" button (links to `signup_url` or shows "No signup link" if null)
   - Link to original Instagram post (small icon/link)

3. **Filtering:**
   - Filter by society (dropdown)
   - Filter by date range
   - Search by event title

4. **Click Tracking (Optional):**
   - When user clicks "Sign Up" button:
     - Log click event (create `event_clicks` table with: event_id, clicked_at, ip_address)
     - Then redirect to actual `signup_url`
   - This allows tracking which events get the most signups

### 5. Event Click Tracking (Optional Enhancement)

If you want to track signup clicks:

**Additional Table:** `event_clicks`
- `id` (auto-increment)
- `event_id` (foreign key to events table)
- `clicked_at` (timestamp)
- `ip_address` (text, optional)
- `user_agent` (text, optional)

**Click Handler:**
- Create route: `/events/{event_id}/signup`
- Log click to `event_clicks` table
- Redirect to actual `signup_url` from events table

### 6. API Response Format

**Success Response (200/201):**
```json
{
  "success": true,
  "message": "Event created successfully",
  "event_id": 123
}
```

**Error Response (400/500):**
```json
{
  "success": false,
  "error": "Validation error: missing required field 'title'",
  "details": {}
}
```

## Implementation Checklist

- [ ] Create webhook endpoint `/api/ingest-event` (POST)
- [ ] Create `events` database table with all required fields
- [ ] Implement webhook handler to receive and store events
- [ ] Create admin review dashboard page
- [ ] Implement approve/reject/edit actions
- [ ] Create public events page
- [ ] Add filtering and search functionality
- [ ] (Optional) Implement click tracking
- [ ] Test webhook with sample payload
- [ ] Set up error handling and logging
- [ ] Configure API authentication (if needed)

## Testing

Once set up, I'll send a test payload to verify the webhook works. The webhook URL will be something like:
`https://your-app.base44.com/api/ingest-event`

Please provide:
1. The webhook URL once created
2. Any required authentication headers/keys
3. Confirmation that the database table is ready

## Notes

- All incoming events should start as "draft" status
- Only approved events should appear on the public page
- The scraper runs every 30-60 minutes, so events may arrive in batches
- Some fields (end_time, location, signup_url) may be null - handle gracefully
- Dates are in ISO 8601 format (UTC) - convert to local timezone for display

