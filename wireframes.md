# Wireframes for Email Marketing SAAS Platform

## 1. Dashboard/Overview Page

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ [Logo] Email Marketing Platform                    [Search] [🔔] [👤] [⚙️] │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│ ┌───────────────┐ ┌─────────────────────────────────────────────────────┐   │
│ │ SIDEBAR       │ │ MAIN CONTENT AREA                                   │   │
│ │               │ │                                                     │   │
│ │ 📊 Dashboard  │ │ ┌─ Performance Overview ─────────────────────────┐ │   │
│ │ 📧 Campaigns  │ │ │                                                 │ │   │
│ │ 🔄 Automation │ │ │ [📈 Delivered]  [📖 Opened]  [👆 Clicked]     │ │   │
│ │ 👥 Contacts   │ │ │   42,642         26,843       525,753          │ │   │
│ │ 📝 Templates  │ │ │   +0.02%         +0.05%       +0.05%           │ │   │
│ │ 🎯 Landing    │ │ │                                                 │ │   │
│ │ 📊 Analytics  │ │ │ [📊 Subscribed]                                │ │   │
│ │ ⚙️ Settings   │ │ │     425                                         │ │   │
│ │               │ │ │     +0.05%                                      │ │   │
│ │               │ │ └─────────────────────────────────────────────────┘ │   │
│ │               │ │                                                     │   │
│ │               │ │ ┌─ Campaign Performance ──┐ ┌─ Schedule Campaign ─┐ │   │
│ │               │ │ │                         │ │                     │ │   │
│ │               │ │ │ Revenue: $24,747.01     │ │ [📅 Calendar View]  │ │   │
│ │               │ │ │ +12% vs last month      │ │                     │ │   │
│ │               │ │ │                         │ │ Today:              │ │   │
│ │               │ │ │ [📊 Bar Chart]          │ │ • Design Test       │ │   │
│ │               │ │ │                         │ │ • Element Design    │ │   │
│ │               │ │ └─────────────────────────┘ └─────────────────────┘ │   │
│ │               │ │                                                     │   │
│ │               │ │ ┌─ Recent Activity ──────────────────────────────┐ │   │
│ │               │ │ │ • Campaign "Welcome Series" sent to 1,250     │ │   │
│ │               │ │ │ • New subscriber added to "Newsletter"         │ │   │
│ │               │ │ │ • Automation "Abandoned Cart" triggered        │ │   │
│ │               │ │ └────────────────────────────────────────────────┘ │   │
│ └───────────────┘ └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 2. Email Builder Interface

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ [← Back] Email Builder - "Welcome Campaign"           [Preview] [Send Test] │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│ ┌─────────────┐ ┌───────────────────────────────┐ ┌─────────────────────┐   │
│ │ ELEMENTS    │ │ EMAIL CANVAS                  │ │ PROPERTIES          │   │
│ │             │ │                               │ │                     │   │
│ │ 📝 Text     │ │ ┌─────────────────────────────┐ │ │ Selected: Header    │   │
│ │ 🖼️ Image    │ │ │ [HEADER SECTION]            │ │ │                     │   │
│ │ 🔘 Button   │ │ │ Logo: [Company Logo]        │ │ │ Background Color:   │   │
│ │ 📊 Divider  │ │ │                             │ │ │ [#ffffff] [🎨]      │   │
│ │ 🏢 Footer   │ │ └─────────────────────────────┘ │ │                     │   │
│ │ 📱 Social   │ │                               │ │ │ Text Color:         │   │
│ │             │ │ ┌─────────────────────────────┐ │ │ [#333333] [🎨]      │   │
│ │ TEMPLATES   │ │ │ [CONTENT SECTION]           │ │ │                     │   │
│ │             │ │ │                             │ │ │ Font Size:          │   │
│ │ 📧 Welcome  │ │ │ Welcome to our platform!    │ │ │ [16px] [▼]          │   │
│ │ 🛒 Promo    │ │ │                             │ │ │                     │   │
│ │ 📰 News     │ │ │ [Drag content here]         │ │ │ Alignment:          │   │
│ │ 🎉 Event    │ │ │                             │ │ │ [◀️] [▶️] [🔘]       │   │
│ │             │ │ └─────────────────────────────┘ │ │                     │   │
│ │             │ │                               │ │ │ [Apply Changes]     │   │
│ │             │ │ ┌─────────────────────────────┐ │ │                     │   │
│ │             │ │ │ [FOOTER SECTION]            │ │ └─────────────────────┘   │
│ │             │ │ │ Unsubscribe | Contact       │ │                         │   │
│ │             │ │ └─────────────────────────────┘ │                         │   │
│ └─────────────┘ └───────────────────────────────┘                         │   │
│                                                                             │
│ [💾 Save as Template] [📱 Mobile Preview] [🖥️ Desktop Preview] [➡️ Next]    │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 3. Automation/Funnel Builder

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ [← Back] Automation Builder - "Welcome Series"                [▶️ Activate] │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│ ┌─────────────┐ ┌───────────────────────────────────────────────────────┐   │
│ │ TRIGGERS    │ │ WORKFLOW CANVAS                                       │   │
│ │             │ │                                                       │   │
│ │ 📧 Signup   │ │     [🎯 TRIGGER]                                      │   │
│ │ 🛒 Purchase │ │     New Subscriber                                    │   │
│ │ 🔗 Click    │ │           │                                           │   │
│ │ 📅 Date     │ │           ▼                                           │   │
│ │ 🏷️ Tag      │ │     [⏰ WAIT]                                         │   │
│ │             │ │     Wait 1 hour                                       │   │
│ │ ACTIONS     │ │           │                                           │   │
│ │             │ │           ▼                                           │   │
│ │ 📧 Email    │ │     [📧 EMAIL]                                        │   │
│ │ 🏷️ Tag      │ │     Welcome Email #1                                 │   │
│ │ ⏰ Wait     │ │           │                                           │   │
│ │ 🔀 Split    │ │           ▼                                           │   │
│ │ ❌ Stop     │ │     [⏰ WAIT]                                         │   │
│ │             │ │     Wait 3 days                                       │   │
│ │ CONDITIONS  │ │           │                                           │   │
│ │             │ │           ▼                                           │   │
│ │ 📖 Opened   │ │     [🔀 CONDITION]                                    │   │
│ │ 👆 Clicked  │ │     Email Opened?                                     │   │
│ │ 🏷️ Has Tag  │ │       │         │                                     │   │
│ │             │ │      Yes        No                                    │   │
│ │             │ │       │         │                                     │   │
│ │             │ │       ▼         ▼                                     │   │
│ │             │ │  [📧 EMAIL]  [📧 EMAIL]                              │   │
│ │             │ │  Tips Email  Reminder                                 │   │
│ └─────────────┘ └───────────────────────────────────────────────────────┘   │
│                                                                             │
│ [💾 Save Draft] [👁️ Preview] [📊 Analytics] [⚙️ Settings]                  │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 4. Landing Page Builder

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ [← Back] Landing Page Builder - "Newsletter Signup"      [👁️ Preview] [🚀] │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│ ┌─────────────┐ ┌───────────────────────────────────┐ ┌─────────────────┐   │
│ │ SECTIONS    │ │ PAGE CANVAS                       │ │ PAGE SETTINGS   │   │
│ │             │ │                                   │ │                 │   │
│ │ 🏠 Header   │ │ ┌─────────────────────────────────┐ │ │ Page Title:     │   │
│ │ 🎯 Hero     │ │ │ [HEADER]                        │ │ │ [Newsletter...] │   │
│ │ ✨ Features │ │ │ [Logo] [Nav Menu]               │ │ │                 │   │
│ │ 💬 Testimonial│ │ └─────────────────────────────────┘ │ │ SEO Title:      │   │
│ │ 📝 Form     │ │                                   │ │ │ [Best News...] │   │
│ │ 🦶 Footer   │ │ ┌─────────────────────────────────┐ │ │                 │   │
│ │             │ │ │ [HERO SECTION]                  │ │ │ Description:    │   │
│ │ ELEMENTS    │ │ │                                 │ │ │ [Get the best] │   │
│ │             │ │ │ Get the Best Marketing Tips     │ │ │                 │   │
│ │ 📝 Heading  │ │ │ Delivered to Your Inbox         │ │ │ Favicon:        │   │
│ │ 📄 Text     │ │ │                                 │ │ │ [Upload] [🖼️]   │   │
│ │ 🖼️ Image    │ │ │ [Email Input Field]             │ │ │                 │   │
│ │ 🔘 Button   │ │ │ [Subscribe Button]              │ │ │ Analytics:      │   │
│ │ 📊 Divider  │ │ │                                 │ │ │ [Google Analytics]│   │
│ │ 🎬 Video    │ │ └─────────────────────────────────┘ │ │                 │   │
│ │             │ │                                   │ │ │ [Save Settings] │   │
│ │             │ │ ┌─────────────────────────────────┐ │ └─────────────────┘   │
│ │             │ │ │ [FEATURES SECTION]              │ │                     │   │
│ │             │ │ │ • Weekly Marketing Tips         │ │                     │   │
│ │             │ │ │ • Industry Insights             │ │                     │   │
│ │             │ │ │ • Exclusive Content             │ │                     │   │
│ │             │ │ └─────────────────────────────────┘ │                     │   │
│ └─────────────┘ └───────────────────────────────────┘                     │   │
│                                                                             │
│ [💾 Save] [📱 Mobile] [🖥️ Desktop] [🔗 Get Link] [⚙️ Form Settings]        │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 5. Contact Management

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ [← Back] Contacts                              [🔍 Search] [+ Add Contact]  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│ ┌─────────────┐ ┌───────────────────────────────────────────────────────┐   │
│ │ LISTS       │ │ CONTACT TABLE                                         │   │
│ │             │ │                                                       │   │
│ │ 📧 All      │ │ [☑️] Name          Email              Status    Tags   │   │
│ │   (2,847)   │ │ ├─────────────────────────────────────────────────────┤ │   │
│ │             │ │ [☑️] John Smith    john@email.com     Active    VIP    │ │   │
│ │ 📝 Newsletter│ │ [☑️] Jane Doe      jane@email.com     Active    New    │ │   │
│ │   (1,234)   │ │ [☑️] Bob Johnson   bob@email.com      Inactive  -     │ │   │
│ │             │ │ [☑️] Alice Brown   alice@email.com    Active    Pro    │ │   │
│ │ 🛒 Customers│ │ [☑️] Mike Wilson   mike@email.com     Active    VIP    │ │   │
│ │   (856)     │ │                                                       │ │   │
│ │             │ │ [< Previous] [1] [2] [3] [Next >]                     │ │   │
│ │ 🎯 Prospects│ │                                                       │ │   │
│ │   (757)     │ │                                                       │ │   │
│ │             │ │                                                       │ │   │
│ │ SEGMENTS    │ │                                                       │ │   │
│ │             │ │                                                       │ │   │
│ │ 🏷️ VIP      │ │                                                       │ │   │
│ │ 🆕 New      │ │                                                       │ │   │
│ │ 💰 High LTV │ │                                                       │ │   │
│ │ 😴 Inactive │ │                                                       │ │   │
│ │             │ │                                                       │ │   │
│ │ [+ New List]│ │                                                       │ │   │
│ │ [+ Segment] │ │                                                       │ │   │
│ └─────────────┘ └───────────────────────────────────────────────────────┘   │
│                                                                             │
│ [📤 Export] [🏷️ Add Tags] [📧 Send Campaign] [🗑️ Delete Selected]          │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 6. Analytics Dashboard

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ [← Back] Analytics                                    [📅 Last 30 Days ▼]  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│ ┌─ Key Metrics ──────────────────────────────────────────────────────────┐   │
│ │                                                                        │   │
│ │ [📧 Emails Sent]  [📖 Open Rate]  [👆 Click Rate]  [🚫 Unsubscribe]   │   │
│ │    12,547           24.3%           3.8%             0.5%              │   │
│ │    +5.2%            +1.2%           +0.3%            -0.1%             │   │
│ └────────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│ ┌─ Performance Over Time ────────────┐ ┌─ Top Performing Campaigns ─────┐   │
│ │                                    │ │                                │   │
│ │ [📊 Line Chart showing:]           │ │ 1. Welcome Series              │   │
│ │ • Email Opens (trending up)        │ │    Open Rate: 45.2%            │   │
│ │ • Clicks (steady)                  │ │                                │   │
│ │ • Unsubscribes (trending down)     │ │ 2. Product Launch              │   │
│ │                                    │ │    Open Rate: 38.7%            │   │
│ │ [Time axis: Last 30 days]          │ │                                │   │
│ │                                    │ │ 3. Weekly Newsletter           │   │
│ └────────────────────────────────────┘ │    Open Rate: 32.1%            │   │
│                                        └────────────────────────────────┘   │
│ ┌─ Audience Growth ──────────────────┐ ┌─ Device & Client Stats ───────┐   │
│ │                                    │ │                                │   │
│ │ [📈 Area Chart showing:]           │ │ Devices:                       │   │
│ │ • New Subscribers                  │ │ • Mobile: 68%                  │   │
│ │ • Unsubscribes                     │ │ • Desktop: 28%                 │   │
│ │ • Net Growth                       │ │ • Tablet: 4%                   │   │
│ │                                    │ │                                │   │
│ │ Current Total: 15,847              │ │ Email Clients:                 │   │
│ │ Monthly Growth: +8.3%              │ │ • Gmail: 45%                   │   │
│ └────────────────────────────────────┘ │ • Outlook: 23%                 │   │
│                                        │ • Apple Mail: 18%              │   │
│                                        │ • Other: 14%                   │   │
│                                        └────────────────────────────────┘   │
│                                                                             │
│ [📊 Export Report] [📧 Email Report] [⚙️ Customize Dashboard]               │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 7. Template Library

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ [← Back] Email Templates                    [🔍 Search] [+ Create Template] │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│ ┌─────────────┐ ┌───────────────────────────────────────────────────────┐   │
│ │ CATEGORIES  │ │ TEMPLATE GALLERY                                      │   │
│ │             │ │                                                       │   │
│ │ 📧 All      │ │ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐       │   │
│ │ 🎉 Welcome  │ │ │[Preview]│ │[Preview]│ │[Preview]│ │[Preview]│       │   │
│ │ 📰 Newsletter│ │ │Welcome  │ │Newsletter│ │Promo    │ │Event    │       │   │
│ │ 🛒 Promo    │ │ │Template │ │Template  │ │Template │ │Template │       │   │
│ │ 📅 Event    │ │ │         │ │          │ │         │ │         │       │   │
│ │ 🎂 Birthday │ │ │[Use]    │ │[Use]     │ │[Use]    │ │[Use]    │       │   │
│ │ 🔄 Follow-up│ │ └─────────┘ └─────────┘ └─────────┘ └─────────┘       │   │
│ │ 🛒 Cart     │ │                                                       │   │
│ │ 📋 Survey   │ │ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐       │   │
│ │             │ │ │[Preview]│ │[Preview]│ │[Preview]│ │[Preview]│       │   │
│ │ STYLES      │ │ │Survey   │ │Thank You│ │Abandoned│ │Re-engage│       │   │
│ │             │ │ │Template │ │Template  │ │Cart     │ │Template │       │   │
│ │ 🎨 Modern   │ │ │         │ │          │ │Template │ │         │       │   │
│ │ 📄 Minimal  │ │ │[Use]    │ │[Use]     │ │[Use]    │ │[Use]    │       │   │
│ │ 🌈 Colorful │ │ └─────────┘ └─────────┘ └─────────┘ └─────────┘       │   │
│ │ 💼 Corporate│ │                                                       │   │
│ │ 🎪 Creative │ │ [Load More Templates]                                 │   │
│ └─────────────┘ └───────────────────────────────────────────────────────┘   │
│                                                                             │
│ [📁 My Templates] [⭐ Favorites] [🔄 Recently Used] [📊 Performance]        │
└─────────────────────────────────────────────────────────────────────────────┘
```

These wireframes provide a comprehensive foundation for the email marketing SAAS platform, covering all major user interfaces and workflows. Each wireframe focuses on functionality and user flow while maintaining consistency with modern design patterns and best practices identified in the research phase.

