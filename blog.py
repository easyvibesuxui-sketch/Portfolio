"""Blog posts for khomeriki.design (/blog/ and /blog/<slug>/).

Same idea as lab.py: one dict per post, `build.py` turns them into pages.

Fields
  slug         URL part, lowercase-with-dashes: /blog/<slug>/
  title        plain text, no HTML
  date         publication date, ISO "YYYY-MM-DD" (sort key, newest first)
  updated      optional ISO date, used as dateModified in JSON-LD
  description  one sentence: list dek, meta description, RSS summary
  tags         list of topic labels; the first one is the article kicker
  cover        optional image path under /assets/blog/ (1600x900 jpg); None = no cover
  cover_alt    alt text for the cover (required when cover is set)
  caption      optional caption under the cover
  body         simple HTML: <p>, <h2>, <h3>, <ul>/<ol>, <blockquote>, <figure>,
               <pre><code>, <table>, <hr>. <pre> blocks and tables are made
               keyboard-scrollable by the build, nothing to add by hand.
  related      case-study slugs from PROJECTS (max 3, shown in this order)
  draft        True = never built into the public site, sitemap or RSS.

Preview drafts locally / on the preview server with
    BLOG_DRAFTS=1 python3 build.py
Draft pages then carry noindex and a "Draft" label. Never commit a build made
with BLOG_DRAFTS=1: run plain `python3 build.py` before committing.

Facts only: no invented metrics, clients or results (same rule as cases.py).
"""

import os

POSTS = [
    # Same-day posts keep this list order (the sort is stable).
    {
        "slug": 'ai-product-designer-workflow',
        "title": 'My AI workflow as a product designer',
        "date": "2027-01-01",
        "description": 'How I split product design work with AI: I decide what to build and the rules, the model writes the code. Three live builds, what broke and the honesty rules.',
        "tags": ['AI workflow', 'Product design', 'Prototyping'],
        "cover": None,
        "cover_alt": "",
        "body": """
<p>Most talk about an AI workflow for product designers is about speed. For me the bigger change is what I hand over at the end: a link people can use, where I used to hand over a Figma file people could only look at. During 2026 I built 31 projects with AI, and each of them has a live URL in my <a href="/lab/">AI Lab</a>. This site is one of them. My day job has not changed: I have been a senior UX designer at syniotec since July 2021, working on enterprise software for construction and rental firms. This article covers how I split the work with the models, three builds that show the split, where it went wrong, and the rules I keep so the work stays honest.</p>
<h2>The split: I decide, the model produces</h2>
<p>The clearest statement of the split is on the lab card for <a href="/lab/#my-toolkits">My ToolKit</a>, a set of 34 browser utilities: a JSON formatter, a HEIC converter, PDF merge, a hash generator, a colour and contrast checker and more. AI produced the front end, the tool logic, the copy, the translations into nine languages and the SEO. My job was to decide what to build and what the rules were. I don’t hand-write front-end code, and I don’t claim to.</p>
<p>A rule, in practice, is a product decision that the code has to carry. For My ToolKit it was one promise: nothing gets uploaded. HEIC files are decoded by the device’s own graphics stack, hashes come from Web Crypto, and PDFs are assembled in memory. The site has no upload endpoint to trust, because nobody ever wrote one. I made that call. The model wrote the code that keeps it.</p>
<p>The second rule was structural. All 34 tools share one shell: the same input panel, the same result block, the same copy and download actions. With that shell in place, a 35th tool costs the model very little to generate. Whether it belongs on the site is still my decision, and it is the part of the job that takes judgement.</p>
<h2>Example one: this portfolio</h2>
<p><a href="/lab/#khomeriki-design">khomeriki.design</a> has no framework and no page builder. A Python script generates every static page from one shell, so the navigation, footer and meta tags can’t drift apart. To edit content, I edit a Python list. This article is an entry in one of those lists too.</p>
<p>The moving background is a GPU particle field. The reference implementation I started from pushed 50,000 particles through a JavaScript loop. Moving the whole simulation into a vertex shader brought it down to one draw call and 12KB, where three.js would have cost 600KB. On a portfolio, how much a page weighs is a design decision as much as an engineering one.</p>
<p>AI got me to a running site fast. Most of the time after that went on contrast, layout drift and cache headers. A demo never has to deal with those. A site people visit can’t skip them.</p>
<h2>Example two: an audit tool that has to show its numbers</h2>
<p><a href="/lab/#uxaudit-ai">UXAudit AI</a> takes a URL and returns a UX and conversion audit in about thirty seconds. It grades the page against WCAG 2.1 and Nielsen’s ten heuristics and ranks each finding by impact divided by effort. It is still in progress: URL and screenshot audits run, while Flow Mode and the paid tiers are being finished.</p>
<p>Most of the design work on this product went into rules for what the model may say. AI design feedback tends to come back as adjectives, such as “the hierarchy could be clearer”. You can’t act on that. So every finding has to carry a measurement: a 2.1:1 contrast ratio, content 69px past the fold, the exact success criterion that fails. You can argue with a measurement and you can fix it.</p>
<p>The ranking is the second rule. Twenty findings of equal weight leave a team stuck. Three high-impact findings that need ten minutes of CSS get fixed the same afternoon.</p>
<p>The tool also has to pass its own test. Its buttons are light blue with dark text, because white text on a mid-blue tops out at 5.2:1. That meets AA and misses AAA, so the conventional choice would have failed the product’s own audit, and the site says so. It also says that a failed audit is never charged. The failure case is where a tool like this earns trust or loses it.</p>
<h2>Example three: six answers to one brief</h2>
<p>Six entries in the lab answer the same brief: admissions pages for International Black Sea University (IBSU) in Tbilisi. One speaks to school-leavers in five scroll chapters. One is a marble-and-serif counter-proposal. One is a hall with six doors that an ink stickman walks through. One is for international applicants, built around the documents they have to notarise. Two tell the same story of a child growing up, one with generated frames and one as an animated film, with identical copy, structure and grant rules.</p>
<p>Two directions for one brief are cheap for a designer to make and valuable for a client, because the question stops being “do you like it?” and becomes “which one?”. With AI writing the code, I can bring working pages to that conversation, where I used to bring mock-ups.</p>
<p>Working versions also show their costs. The ink gallery takes about fifteen seconds to load and asks for effort before it gives anything back. That suits a school-leaver browsing at midnight and fails a parent checking tuition fees, which is why it sits beside conventional proposals and doesn’t replace them. A static mock-up would have hidden that trade.</p>
<h2>Where it fought back</h2>
<p>The lab cards list the problems as well as the wins. Three of them taught me the most.</p>
<p>Tone. <a href="/lab/#belly-bell">Belly Bell</a> offers pregnancy and fertility calculators, and it is the project where I argued with the generated drafts most. AI will write in a more confident voice than a health subject deserves. The editorial rules exist to stop it: the site names Naegele’s rule, frames a due date as a window rather than a day, labels the Chinese gender predictor as entertainment with no scientific basis, and defers to a midwife or obstetrician on every page.</p>
<p>Growth without pruning. On <a href="/lab/#myclacks">myclacks</a>, a set of financial calculators in fourteen languages, the tool list grew faster than the navigation did. Generation makes adding easy and makes pruning invisible. One percentage calculator ended up in two sections.</p>
<p>Details at the edges. On one of the IBSU concepts, the hero headline breaks mid-word at some widths, “carved in ston / e”, because a word-break rule on the display type was set too aggressively. The lab card lists it as a known issue, so a reader doesn’t have to find it first.</p>
<p>None of these were code problems a model could have caught by itself. Each one needed a person to decide what the product should be.</p>
<h2>The honesty rules I keep</h2>
<p>Building in public with AI needs rules about what you say you made. I keep three.</p>
<ul>
  <li><strong>Say which media is generated.</strong> The imagery on <a href="/lab/#hadal-house">Hadal House</a>, MyPoker and Space Odyssey was made with Kling, and each page says so.</li>
  <li><strong>Leave empty numbers empty.</strong> The counters on Gifty’s landing page read zero because they are wired to real figures that have not arrived yet. On Inverse, the platform price is marked as awaiting commercial sign-off. A client might plan around a number, so it should say when it isn’t settled.</li>
  <li><strong>Say what I didn’t do.</strong> AI wrote the code for these projects. I decided what they are for, what they must never do and when they were good enough to publish.</li>
</ul>
<h2>The same split in client work</h2>
<p>This split between model and person runs through my enterprise work too. In <a href="/work/syniotec-ram/">syniotec RAM</a>, the rental platform I design, the handover at the depot gate is the document that decides return disputes. The person doing it stands in a yard with a phone and a customer waiting, and every field they have to type is a field they will guess. So the model reads tank level, soiling and visible damage from the handover photographs and proposes them. The operator confirms or corrects them and signs.</p>
<p>The model drafts and a person signs, because the document only has value when somebody is accountable for it. I build my lab projects the same way. The model produces the code and copy, and I decide what goes live under my name. The Inverse stocktaking tool follows the same rule: the system counts what it can see on a shelf photo and says how sure it is, and nothing reaches the ledger until a person confirms it.</p>
<h2>What changes for a product designer</h2>
<p>The design questions move earlier and get sharper. What is this product for? Which rule must it never break? What does done mean? The model can’t answer those for you, and it will build whatever you give it, including the wrong thing.</p>
<p>I have also taken courses on the tools: Anthropic’s Claude Code in Action and Building with the Claude API courses, and the Interaction Design Foundation’s AI for Designers course, which I finished with distinction in the top 10% of the class.</p>
<p>You can open every project mentioned here, with its stack and my notes, in the <a href="/lab/">AI Lab</a>, and see the same model-drafts, person-signs rule in a shipped enterprise product in the <a href="/work/syniotec-ram/">RAM case study</a>. If you are hiring a product designer who can take an idea to a working, live prototype and knows where the model stops, <a href="/contact/">get in touch</a>.</p>
""",
        "related": ['syniotec-ram'],
    },
    {
        "slug": 'construction-software-ux',
        "title": 'Construction software UX: plan the crew',
        "date": "2026-12-17",
        "description": 'Why construction software should plan the excavator, the qualified driver and the lorry together, and how that shaped SAM on desktop and on site.',
        "tags": ['Construction software', 'B2B SaaS', 'UX design'],
        "cover": None,
        "cover_alt": "",
        "body": """
<p>Construction software UX runs into a planning problem that no screen can hide. Nobody schedules an excavator. A foreman schedules an excavator, a driver who is allowed to operate it and a lorry to move it, and all three have to be free in the same slot. I have worked on syniotec’s Smart Asset Manager (SAM) as a senior UX/UI designer since July 2021, alongside two product managers, four developers and the field operations team. SAM is a platform for construction firms. It covers projects, requests, crews, equipment, warehouses, personnel, dispatch and the workshop. The <a href="/work/syniotec-sam/">SAM case study</a> shows the screens. This article explains the decisions behind them.</p>
<h2>Construction software UX starts with one question</h2>
<p>Construction software tends to come as one of two products. Fleet tools plan machines. Workforce tools plan people. A construction company needs both at once, because the question on site is simple: can this job happen on Tuesday?</p>
<p>If you plan the machine in one tool and the operator in another, the schedule only works while somebody in the office remembers who holds which certificate. Once any one part gets planned on its own, the plan turns into fiction. SAM has eight object types, and six departments edit the same week. So the first design question came before any engineering question: what does a planner assign?</p>
<h2>Make the crew the thing you assign</h2>
<p>In SAM, the planning surface takes equipment and personnel in the same action. The crew becomes the object a planner assigns to a project. Customers define their own crew types, because a road-building crew and a pipeline crew have different shapes. Any template we fixed in advance would have been wrong for most of the market.</p>
<p>This moves knowledge out of people’s heads and into the system, where the software can check it. Does the crew include someone qualified for that machine? Is everyone free that week? The planner still makes the call. They no longer have to make it from memory.</p>
<h2>Treat qualifications as a scheduling constraint</h2>
<p>A certificate that expires next month is a scheduling fact. In many companies it lives in a personnel file, where planners never look. In SAM, certificates, their expiry dates and their status sit in the scheduling view, next to the assignment. When the planner sees the expiry at the moment of booking, you avoid the kind of mistake that only surfaces when an inspector arrives on site.</p>
<p>The same view shows absence and holiday. A planner gets one answer about availability instead of three systems agreeing by accident.</p>
<h2>Give every request an identity</h2>
<p>A request for a resource used to exist only as a conversation. You cannot queue, prioritise or measure a phone call. In SAM, a site can ask for a machine, equipment or people, and the request carries its own status from raised to approved. The foreman can check where the ask has got to without phoning the office again.</p>
<p>I redesigned the request itself as part of a larger round on SAM. It starts from a pre-filled form with a map for the delivery point, so dispatchers and foremen answer fewer questions the system already knows. A request can go out on its own or join a bulk request. On the project profile, resources and open requests now share one table with a status bar, filters and sorting. Project information and its requests became one interface instead of two.</p>
<p>STRABAG’s divisional planning described the effect in its own words: “SAM suggests suitable devices for the machine inquiries. That saves a lot of time and phone calls.”</p>
<h2>Test navigation with the people who use it</h2>
<p>As syniotec added modules, the sidebar grew into a list of everything the product could do. I regrouped it around the four things a planner thinks in: projects, equipment, personnel and collaboration. The result is a compact, collapsible rail that shows either icons or module names.</p>
<p>We tested the navigation and request variants in A/B tests with construction users before the redesign shipped. A design review would have chosen between the variants on taste. I would rather let the people who plan sites every week pick between two working versions than guess on their behalf.</p>
<h2>Use time and place as the two lenses</h2>
<p>Everything in SAM resolves to time or place. A project is a location with a duration. A machine is a position with a schedule. An employee is availability with certificates attached. The calendar and the map therefore repeat across projects, equipment and personnel as shared views. A user learns them once and reads every part of the product with them.</p>
<p>Geofences hang off the same map. A project or a warehouse gets a boundary, and a machine that leaves it raises an alarm. Security turns into a property of a place the user has already drawn, so nobody needs a separate tool for it.</p>
<h2>Design for machines you did not sell</h2>
<p>A construction company buys its fleet over twenty years from a dozen suppliers. SAM reads cross-manufacturer telematics and the AEMP 2.0 standard, so customers do not have to re-equip before they can start. The design consequence is uneven data. A machine that reports only its position has to sit beside one that reports hours, fuel and fault codes, and the sparse one must not look broken.</p>
<p>For me this was the harder discipline. Each time an interface assumed rich telematics, it shut out the customer with a mixed, twenty-year-old fleet. That customer is most of the market.</p>
<h2>Put the phone where the work happens</h2>
<p>SAM’s original research found that field staff routed around the software because a phone call was faster. The desktop rebuild answered that for dispatchers and the office. The person driving to Hamburg with a machine on the back needed something else, and since 2022 I have also designed <a href="/work/syniotec-sam-mobile/">SAM mobile</a> for them.</p>
<p>Nobody opens that app to manage assets. People open it to start a shift or to prove they delivered something. So the home screen works as a launcher of large tiles: look up equipment, add or edit it, configure its telematics, move it, track time, send it to the workshop. Tiles a role cannot use appear greyed out. Hiding them would leave people asking colleagues what they are missing.</p>
<p>Time tracking opens on one sentence, such as “your shift starts in nine minutes”, and one full-width button. Leave requests sit beneath it with a plain status, pending or approved. A delivery shows a map, the time left and the ETA to the next stop, with a single confirm action in reach of a thumb. The bottom bar holds four tabs: Home, Fleet, Projects and Crew. The client is a German operation and crews call the workshop the Werkstatt, so the interface calls it that too.</p>
<p>Technical inspections follow the same rule. An examiner completes the VDBUM protocol on a phone at the machine, with photographs and a signature, and SAM files it back into the equipment profile as a PDF. The proof stays with the asset instead of in somebody’s folder. Stehnle, a SAM customer, reports spending 45% less time on its yearly technical inspection paperwork. That figure describes the product our whole team built, not my design work alone.</p>
<h2>One vocabulary across desktop and mobile</h2>
<p>Different people built SAM’s six modules in different quarters. A shared library keeps them reading as one product: a named palette with its own status colours, buttons and inputs drawn in every state, tables in three densities and one administration page layout that every module is assembled into. The mobile app shares the same tokens, states and component behaviour, so a status in a driver’s hand means what it means on a dispatcher’s timeline. I wrote up that library in the <a href="/work/syniotec-ds/">syniotec design system case study</a> and in <a href="/blog/b2b-saas-design-system/">an earlier article on B2B SaaS design systems</a>.</p>
<h2>What I would bring to the next construction product</h2>
<p>Start with the question the site asks, then check whether your data model can answer it. If the real question is whether a job can happen on Tuesday, a product that plans only machines or only people answers half of it. For SAM, joining the two halves was worth more than improving either one.</p>
<p>Then follow the record back to where it starts. In SAM, shifts, transports, workshop jobs and equipment changes get entered on site. Before that, the platform ran a few hours out of date at the moments when accuracy mattered most.</p>
<p>STRABAG manages more than 12,000 employees in SAM and is rolling it out to all 13 of its German directorates, under a six-year contract signed after almost three years as a partner. syniotec and its customers published those figures. They describe the product a team built, not design work alone.</p>
<p>The full story, with screens, is in the <a href="/work/syniotec-sam/">SAM case study</a>. If you are building software for construction, rental or field teams and want a designer who does field research with dispatchers and site managers, <a href="/contact/">get in touch</a>.</p>
""",
        "related": ['syniotec-sam', 'syniotec-sam-mobile', 'syniotec-ds'],
    },
    {
        "slug": 'b2b-saas-design-system',
        "title": 'A B2B SaaS design system that holds',
        "date": "2026-12-07",
        "description": 'How I documented components, states and page patterns for a six-module B2B SaaS platform, so new requirements could join a shared system.',
        "tags": ['B2B SaaS', 'Design systems', 'Product design'],
        "cover": None,
        "cover_alt": "",
        "body": """
<p>A B2B SaaS design system has to do more than make screens look related. I worked on one for syniotec’s Smart Asset Manager (SAM), a construction platform with six modules and eight object types. My task was to document the decisions that let those parts behave like one product as the platform grew. The library reached 42 pages in Figma. The useful measure was whether a new requirement could become another part of the system, rather than another exception.</p>
<h2>Why a B2B SaaS design system needs to account for drift</h2>
<p>SAM covers projects, equipment, personnel, crews, warehouses, dispatch and workshop. Different modules arrived over time, with different deadlines and work moving across product and engineering. Without shared rules, each new part could invent its own buttons, tables and status meanings.</p>
<p>That kind of inconsistency costs more than visual polish. A dispatcher who learns where a filter sits on one screen should be able to find it in the next. A red status should mean the same thing in planning and workshop. When familiar controls move or change meaning, people have to stop and interpret the interface instead of carrying out the work they came to do.</p>
<p>The system therefore needed to answer practical questions: Which colours can represent status? What does a focused input look like? How dense can a table become? Where does search sit on an administration page? If I left any of those undecided, a later screen would answer them differently.</p>
<h2>Components are defined by their states</h2>
<p>I use a component’s states as a test of whether its specification is complete. A button can look finished in its default state and still leave a developer guessing about focus, loading or disabled behaviour. Those gaps tend to become local decisions, and local decisions are how a shared interface starts to split.</p>
<p>For SAM, buttons were documented across six states: default, hover, focus, focus hover, disabled and loading. The matrix also covered three sizes, three visual variants, and whether the button carried zero, one or two icons. That detail was useful because someone building a new flow could select a defined combination instead of interpreting a screenshot.</p>
<p>Inputs had their own state rules. Large, default and small inputs included error, phone, text and number variants. Redlines showed spacing; notes specified type sizes and colour values. The border changed weight between resting and active states. This made focus visible through a consistent rule, rather than through an ad hoc colour choice.</p>
<p>Status needed similar care. In a product that tracks requests, transport and inspections, colour alone is too easy to misuse. I documented status as a component with four sizes and seven states, alongside the colour-usage rules. The component names and the rules helped keep a pending state recognisable across modules.</p>
<h2>Tables need a density rule, not a redesign</h2>
<p>SAM is table-heavy. A planner may need to scan a long list, compare records and change filters without leaving the page. A table designed only for a roomy presentation view would not suit every workflow, while separate designs for every density would create another maintenance problem.</p>
<p>The data sheet therefore had three densities: large rows at 56 pixels, default and small. The same component included a title and count, keyword search, filters, settings, sorting and zebra stripes. The layout could become denser when a screen needed it without changing the table’s basic language.</p>
<p>Date controls also needed a domain-specific pattern. Construction teams plan around calendar weeks, represented in the library as a KW chooser, alongside date, time and date-time pickers. A generic calendar would miss how the product’s users organise schedules. Documenting week selection alongside standard date controls made the requirement visible to the next designer working on a planning screen.</p>
<h2>A reusable page pattern reduces new decisions</h2>
<p>A component library does not make an application coherent if every module arranges the components differently. I documented an administration page frame that each module could assemble from: a collapsible icon rail, page title, tabs, search, a secondary action, a create action, a list, an empty state and a count.</p>
<p>That frame meant a new module did not need a fresh debate about where search belongs or how a list page begins. The module still had its own data and actions. Its basic structure remained familiar. In administrative software, that familiarity matters: people rarely use every module, and a consistent frame makes the less familiar ones easier to recognise.</p>
<p>The Figma library reached 42 pages, covering colour, type, icons, controls, date pickers, data sheets, filters, notifications, maps and page layouts. The count is less important than having the rules close to the components. I wrote guidance beside the examples, so designers and developers could see both the part and its intended use in the same place.</p>
<h2>What changed when the system was used</h2>
<p>SAM’s modules could share parts rather than redrawing common controls for each new requirement. New needs became additional pages in the library instead of exceptions in the product. That helped the six modules and eight object types keep a common vocabulary.</p>
<p>This system sat alongside the work on SAM, not apart from it. The product’s planning patterns and interface components had to support the same workflows. The <a href="/work/syniotec-sam/">SAM case study</a> explains how equipment, personnel and crews were planned together. The <a href="/work/syniotec-ds/">design system case study</a> shows how the library documented that shared language. For the mobile side, see <a href="/work/syniotec-sam-mobile/">SAM mobile</a>.</p>
<p>A design system cannot guarantee consistency by existing in a file. People have to use it, maintain it and extend it when the product changes. The practical test is the next module: can a team add a real capability without inventing a second button language, table grammar or status palette?</p>
<h2>What I would document first</h2>
<p>For an enterprise product, I would begin with the patterns people repeat most: inputs, buttons, tables, statuses and page structures. I would record their meaningful states and sizes, then add domain-specific controls when the product requires them. This order keeps documentation tied to actual work rather than to an abstract catalogue.</p>
<p>I would also keep each rule close to its example. In this project, putting the usage notes beside the component helped the library serve both design and implementation. A separate document may be useful for deeper rationale, but the everyday decision should not require hunting through another file.</p>
<p>The part I would preserve is the discipline of drawing states nobody asks for. Focus hover, loading and disabled states are easy to skip when the deadline is attached to a happy path. They are also the states a team will improvise if the library leaves them blank.</p>
<p>For me, a B2B SaaS design system earns its place when it removes repeated decisions without flattening the product’s domain. It gives the team a stable starting point, and it leaves room to add the next real requirement.</p>
""",
        "related": ['syniotec-ds', 'syniotec-sam', 'syniotec-sam-mobile'],
    },
    {
        "slug": 'equipment-rental-software-ux',
        "title": 'Equipment rental software UX at the gate',
        "date": "2026-12-07",
        "description": 'How I designed rental software around overuse alerts, handover evidence and billing, the moments where equipment rental operations can lose money.',
        "tags": ['Equipment rental', 'B2B SaaS', 'UX design'],
        "cover": None,
        "cover_alt": "",
        "body": """
<p>Equipment rental software UX has to account for two moments that are easy to overlook in a planning dashboard: when a machine leaves the yard and when it comes back. I worked on Syniotec RAM, a rental platform for bookings, fleet, handovers and invoicing. The product problem was clear: teams need to know how equipment is used during a contract, and they need a record of its condition at both ends. I designed the experience around those points of exchange, where the information can affect what happens next.</p>
<h2>Equipment rental software UX starts at the contract’s edges</h2>
<p>A rental contract sets an agreed period and terms. A contract might say eight hours a day while the site runs the machine for twelve, while the actual use sat in a report that might be read too late. A returned machine could also arrive with damage or a low fuel level, leaving the rental company and customer with different recollections of its condition.</p>
<p>Those problems have different causes, but both come down to delayed or incomplete information. A utilisation figure in a report does not help a planner act while the rental is active. A condition form filled in at a desk does not provide the same evidence as a record made beside the machine.</p>
<p>So I focused on the two edges of the contract: monitoring use while it is under way, and capturing condition when equipment changes hands. The planning board still mattered, but the moments around dispatch and return carried the information that could support an operational or billing decision.</p>
<h2>Overuse works better as an alert than as a report column</h2>
<p>RAM compares contracted hours with actual machine hours. A number in a report asks someone to notice it, understand it and decide whether it needs action. If that happens after the useful moment, the data has not helped the person who could respond.</p>
<p>I designed overuse as a notification when actual hours exceed the contract. The alert can give the rental team a reason to contact the customer while the rental is active. The same hours also help the depot anticipate servicing, since heavier use can bring a service interval forward.</p>
<p>I did not treat the number as a guaranteed financial result. The interface presents information for people to assess and act on. In a rental workflow, the person handling the contract needs enough context to decide what to do, and a figure on its own cannot make that decision for them.</p>
<p>The planning board provided the surrounding context. It put a calendar and map side by side, with availability visible and bookings that could be rearranged as plans changed. Reservations could hold a machine before it became a contract, and the board showed ongoing, planned and completed rentals. A planner could work through the week without switching between disconnected views.</p>
<h2>A handover protocol is evidence, not paperwork</h2>
<p>The handover protocol is a central document in the RAM case. It records equipment condition with photographs and a customer signature at the point of exchange. That timing matters: the person completing it is beside the asset, rather than trying to reconstruct its condition later from memory.</p>
<p>The protocol goes to the customer for acceptance and signature, then stays stored centrally. Both parties can refer to the same record if a question about condition comes up. A signed document does not prevent every disagreement, but it gives the discussion a shared point of reference.</p>
<p>The flow also uses image recognition to propose details such as tank level, soiling and visible damage from handover photographs. The operator confirms or corrects those suggestions. I wanted the model to take on repetitive observation while leaving the accountable choice with the person who signs the document. An AI suggestion should not turn into a record of fact without a human check.</p>
<p>Capturing the protocol on a phone supports the place where handovers happen: the yard or the customer’s site. The digital form needs to work at that point, with the customer and the machine present. Otherwise, the team is asked to complete a record after the evidence has left their hands.</p>
<h2>Rental software needs one model for different contracts</h2>
<p>The product could not treat every booking as a machine rented in the same way. The RAM model covers five contract types: rent, rent-to-own, sub-rental, a machine with its operator and internal hire between a group’s own companies. It also covers four bookable product kinds: equipment, personnel, services and inventory.</p>
<p>Those categories affect more than what a planner sees. Rates can change by rental length, items can join an equipment booking, and parts of a delivery can return while the rest remains on site. A machine can also go off-hire temporarily without ending the contract. Each state needs to make sense to the planner, the yard and the billing process.</p>
<p>The design challenge was to represent those differences without creating a separate flow for every combination. A single rental model gave the team a consistent way to understand a contract while still allowing different products and terms. It also meant a planner could see the parts of a booking that needed to agree, rather than having to remember which screen owned each detail.</p>
<h2>The invoice should follow the rental record</h2>
<p>I designed billing information to come from the rental period and rates, with the customer’s enterprise resource planning (ERP) system handling the downstream accounting. This avoids entering the same rental details again in a separate billing step. RAM synchronises invoices to the accounting system and marks them as managed there, so teams do not edit the same document in two places.</p>
<p>That connection matters in established rental businesses, which already run their own systems. The product uses open interfaces and AEMP 2.0, an equipment data exchange standard, to work with customers’ existing environments. The design has to make the hand-off clear without pretending the rental platform replaces every tool around it.</p>
<p>HOCH runs more than 8,000 rental assets in RAM, a figure published by syniotec and HOCH. It describes the customer’s fleet in the product, not a result of my design work. The <a href="/work/syniotec-ram/">RAM case study</a> gives the product context, while <a href="/work/syniotec-ram-mobile/">RAM mobile</a> focuses on the experience used in the yard.</p>
<h2>Design around the moment the work happens</h2>
<p>Equipment rental software UX becomes clearer when the interface follows the sequence people already work through: plan a booking, dispatch the asset, record what happens during use, then capture its return. Each step should leave the next person with information they can trust.</p>
<p>That principle shaped my decisions on RAM. The board gave planners a view of time and availability. Alerts brought overuse into view while a contract was still active. The handover protocol recorded condition with photos and a signature. The billing information followed the rental rather than asking staff to re-enter it.</p>
<p>I would start a similar product by tracing the physical exchange of the asset and the business record attached to it. Who has the equipment? What condition did it leave in? What changed during the rental? Which system should receive the resulting invoice? Those questions expose the points where a screen can either preserve evidence or leave someone to reconstruct it later.</p>
<p>The gate is not the whole product. Planning, inventory, rates and integrations all have to work together. But designing around the handover and the hours made the rest of the system answer to the events that matter to rental teams and customers.</p>
""",
        "related": ['syniotec-ram', 'syniotec-ram-mobile'],
    },
    {
        "slug": 'open-banking-consent-ux',
        "title": 'Open banking consent UX',
        "date": "2026-12-07",
        "description": 'How I designed a bank consent flow around three clear data scopes, named institutions and individual account choices.',
        "tags": ['Open banking', 'Fintech UX', 'Consent design'],
        "cover": None,
        "cover_alt": "",
        "body": """
<p>Open banking consent UX asks a customer to decide what financial information another institution can access. I worked on a consent portal for Halyk Bank in 2021, where a customer could grant another bank access to selected accounts. The design challenge was to keep the choice specific enough to be meaningful without turning the screen into an unreadable wall of permissions. I organised the decision around three kinds of data, then let customers choose accounts within each kind.</p>
<h2>Open banking consent UX needs a clear request</h2>
<p>The consent flow in my case study involved a named requesting institution, TBC Bank, asking a Halyk customer to grant access to account information. The customer needed to know who was asking and what information they were choosing to share. A generic label such as “a third party” would hide the part of the decision that matters most.</p>
<p>The request separated data into three scopes: balances, transactions and account details. These are different permissions. A customer might agree to share balances while declining transaction history. The design needed to preserve that distinction rather than presenting a single Allow button that granted everything or a flat list of checkboxes that made every detail look equally difficult.</p>
<p>Regulation required the consent to be specific and revocable. “Specific” was the hard part: a customer with three accounts in three currencies is looking at nine possible grants per scope. The interface design focused on making the bank, the data and the choices visible before consent.</p>
<h2>Group permissions by the kind of data</h2>
<p>The first design decision was to make the three scopes visible as separate blocks. Each block listed the customer’s accounts and currencies, so the customer could decide about balances, transactions and account details independently.</p>
<p>That structure turned a long grid into a smaller set of questions. Within each scope, the customer could select all accounts at once or choose them individually. A control at the top also let someone select everything. The shortcut made the common all-in choice more direct while preserving individual control for customers who wanted to be selective.</p>
<p>Nothing was preselected. That matters because the screen should record an active decision, not a default the customer might miss. The consent action remained unavailable until the customer made a choice. The terms had their own link and a separate checkbox, so agreeing to terms did not get bundled invisibly with permission selection.</p>
<p>Grouping did not remove the underlying choices. It changed how they were presented. A person could see the high-level scope first, then make an account-level decision within it. In this flow, hierarchy made granularity easier to scan.</p>
<h2>Name the institution before showing permissions</h2>
<p>The request named TBC Bank directly in the consent statement. A customer should not need to infer which organisation will receive access from a product name, an app icon or a vague reference to a third party.</p>
<p>That choice also framed the decision honestly. The customer was authorising a named institution to access selected information held by Halyk. Naming the organisation did not make the decision for them; it gave them the information needed to decide.</p>
<p>The identity of the requester appeared before the scope controls. That order helped the screen answer the first question before moving to the details of what would be shared. The screen could then show the three scopes and the account list under each one without obscuring who was asking.</p>
<h2>Protect account details during sign-in</h2>
<p>Before the consent options appeared, customers completed two authentication steps: username and password, followed by an SMS code. The account list included sensitive information, so the portal did not reveal IBANs to a visitor who had not completed both steps.</p>
<p>The code entry appeared in place, with a resend control beside it. That kept the second factor within the sign-in flow rather than making it feel like a separate destination. The customer could see where the code had gone and continue once they received it.</p>
<p>This sequence was part of the product experience, not a decorative prelude. Consent is only meaningful if the person making the decision is the account holder. The interface had to protect the information before presenting the choice, then make the choice readable once the customer was authenticated.</p>
<h2>Keep commercial messages away from the decision</h2>
<p>In my reflection on the project, I identified the promotional rail beside the consent panel as something I would challenge again. It showed a savings card and a “switch from another bank” offer near a permission decision. Those messages competed for attention at a moment when the customer needed to understand what they were authorising.</p>
<p>A consent screen has a particular job. If another message does not help the customer assess the request, it can make the decision harder to read. I would argue for removing that promotional space before adding more explanatory content. The customer should be able to focus on the institution, the data scopes and the controls that express their choice.</p>
<h2>What I would carry into another fintech flow</h2>
<p>The first lesson I would take is to structure the decision around the meaning of the permission. Customers can reason about balances, transactions and account details more readily than an undifferentiated list of data fields. A good hierarchy can shorten the visual task without taking away control.</p>
<p>The second is to name the organisation making the request. Consent copy should not conceal the party receiving access behind “the app” or “a third party” when the institution is known. A clear name gives the customer a concrete subject for the decision.</p>
<p>The third is to separate the stages. Authenticate first, explain who is asking, then let the customer choose scopes and accounts. Terms should remain visible as part of the decision, rather than becoming an unrelated checkbox that appears after the choice.</p>
<p>I would also test the complete task with customers, including the case where they want to share one kind of information but not another. I don’t have measured outcomes for this flow, so I would not claim a conversion improvement or a reduction in support calls without evidence. The test should tell the team whether people understand each scope and can complete the choice they intend.</p>
<p>The <a href="/work/halyk-open-banking/">Halyk Open Banking case study</a> shows the permission flow in more detail. For a different kind of banking journey, see <a href="/work/halyk-onboarding/">Halyk onboarding</a> and the <a href="/work/halyk-bank/">deposit experience</a>.</p>
<p>Open banking consent UX is not about making every option look effortless. It is about showing the customer what they are being asked to share, who will receive it and how to make a narrower choice. In this project, three scopes made that decision legible while preserving a choice at account level.</p>
""",
        "related": ['halyk-open-banking', 'halyk-onboarding', 'halyk-bank'],
    },
    # Placeholder so the build has something to render in draft preview.
    # Not an article: replace it with an approved post (and drop this entry)
    # before publishing.
    {
        "slug": "draft-placeholder",
        "title": "Draft placeholder — not an article",
        "date": "2026-12-07",
        "description": "Placeholder entry that shows how an article page is laid out. It is a draft and is never published.",
        "tags": ["Placeholder", "Draft"],
        "cover": None,
        "cover_alt": "",
        "body": """
<p>This is placeholder text. It only exists so the article layout can be checked in the draft preview: body copy, headings, lists, a quote, a code block and a table. Replace the whole entry with a real, fact-checked article before anything is published.</p>
<h2>Placeholder heading, level two</h2>
<p>Placeholder paragraph with an <a href="/work/">inline link to the work page</a> and a piece of <code>inline code</code>. The reading column is capped near 680px so lines stay readable.</p>
<ul>
  <li>Placeholder list item one.</li>
  <li>Placeholder list item two, a little longer so it wraps onto a second line on narrow screens.</li>
  <li>Placeholder list item three.</li>
</ul>
<h3>Placeholder heading, level three</h3>
<ol>
  <li>First placeholder step.</li>
  <li>Second placeholder step.</li>
</ol>
<blockquote><p>Placeholder quotation used only to check the quote style.</p><footer>Placeholder attribution</footer></blockquote>
<pre><code>// placeholder code block
const placeholder = true;</code></pre>
<table>
  <thead><tr><th>Column</th><th>Placeholder</th></tr></thead>
  <tbody><tr><td>Row one</td><td>Placeholder value</td></tr><tr><td>Row two</td><td>Placeholder value</td></tr></tbody>
</table>
<hr>
<p>End of placeholder text.</p>
""",
        "related": ["syniotec-ds", "syniotec-sam"],
        "draft": True,
    },
]


def show_drafts():
    """True only for preview builds (BLOG_DRAFTS=1)."""
    return os.environ.get("BLOG_DRAFTS") == "1"


def published_posts(include_drafts=False):
    """Posts newest first. Drafts and undated entries stay out unless
    include_drafts is set (preview builds only)."""
    return sorted(
        (p for p in POSTS
         if p.get("date") and (include_drafts or not p.get("draft"))),
        key=lambda p: p["date"],
        reverse=True,
    )
