# khomeriki.design Portfolio: სესიის შეჯამება

> გადაცემის დოკუმენტი Paperclip-ის AI გუნდისთვის. დაწერილია 2026-12-07-ს, repo-სა და git-ის ისტორიის შემოწმებით. სადაც ფაქტი უცნობია, წერია „უცნობია“. პაროლები, ტოკენები და API key-ები აქ არ არის.

## 0. პროექტის ბარათი

**Repo:** `easyvibesuxui-sketch/Portfolio` (GitHub)

**ბრენჩები:**
- `main` — production. Vercel ყოველ push-ზე ავტომატურად აქვეყნებს. **უახლესი კოდი აქ არის** (`4fe6835`, PR #28).
- `claude/eager-babbage-fs3ac3` — ამ სესიის სამუშაო ბრენჩი. ყველა PR აქედან squash-merge-ით გადავიდა `main`-ში. ამ დოკუმენტის commit-იც აქ დევს.
- `seo/case-study-schema-2026-12-01` — სხვა სესიის ბრენჩი. მისი შინაარსი PR #28-ით უკვე `main`-შია.

**Pull request-ები:** ღია PR არ არის. #1–#28 ყველა merged-ია. მთავარები:
- #2 favicon (Kling-ის თვალი)
- #3, #4, #8–#14, #17–#19 AI Lab-ის ცვლილებები
- #5 მობაილის გასწორებები
- #6, #7 CV ჩამოსატვირთად და CV v3
- #15 work-ისა და ქეისების სურათები
- #16 contact-ის აიქონები
- #20 SAM/RAM-ის ციფრები და CV
- #21, #22 Portfolio PDF
- #23 Halyk 2021 და Smart Asset Manager
- #24 Design System-ის ქეისი
- #25 ხელით კოდის წერის მტკიცებების ამოღება
- #26 Tools სექცია
- #27 Marketcolor-ის თანამდებობა
- #28 SEO JSON-LD

**Live ლინკები:**
- საიტი: https://www.khomeriki.design (apex `khomeriki.design` გადამისამართდება `www`-ზე). Hosting: Vercel, პროექტი `portfolio`. DNS: Wix, ჩანაწერები Vercel-ზე მიუთითებს. დომენი განახლებულია 2027-10-19-მდე.
- CV PDF: https://www.khomeriki.design/assets/cv/Nodari_Khomeriki_Senior_Product_Designer_CV.pdf
- Portfolio PDF: https://www.khomeriki.design/assets/cv/Nodari_Khomeriki_Portfolio.pdf
- AI Lab-ის პროექტები ცალკე GitHub Pages-ზეა, `easyvibesuxui-sketch.github.io/<repo>/`. ზოგს საკუთარი დომენი აქვს. სრული სია `lab.py`-ის `live` ველშია.

**Figma:**
- syniotec-ის Design System ბიბლიოთეკა (ასლი): https://www.figma.com/design/uNTCaDLpRs00HJFMOWXxP6/Design-system-library--Copy-?node-id=4076-2
- fileKey: `uNTCaDLpRs00HJFMOWXxP6`. ფაილს 42 გვერდი აქვს.
- გამოყენებული node-ები:
  - `0:1` Colors
  - `4076:2` Typography
  - `1011:47597` Buttons
  - `782:13423` Input architecture
  - `6265:246` Status Component
  - `854:2332` Data sheet
  - `1363:4542` Date Picker Calendar
  - `7966:17386` Administration Page layout
  - `4408:3445` Navigation
  - `5508:4645` Map
  - `86:1349` Icons

**Tech stack:** ხელნაწერი static site, framework-ისა და bundler-ის გარეშე, npm-ის გარეშე.
- Python-ის გენერატორი (`build.py`) HTML-ს აწყობს. დაგენერირებული HTML commit-ში დევს, ანუ repo თვითონ არის საიტი.
- CSS: `assets/css/glass.css`, დაახლოებით 4,200 ხაზი.
- JS: `assets/js/glass.js`, `eyes.js`, `peek.js`, `nebula.js` და vendored GSAP, ScrollTrigger და Lenis.
- PDF-ები Playwright/Chromium-ით რენდერდება.

**ბრძანებები:**
```bash
pip install Pillow numpy            # build.py-ს სჭირდება, სხვაგვარად ზოგ cover-ს სხვა markup-ით წერს
python3 build.py                    # ყველა გვერდის რეგენერაცია (ამჟამად: 39 pages · 33 projects · 33 case studies)
python3 -m http.server 8000         # ლოკალური preview: http://localhost:8000
git status                          # build-ის მერე: მოულოდნელად ხომ არ შეიცვალა work/*/index.html

# CV PDF (ერთი გვერდი, A4)
node tools/resume/render.mjs tools/resume/cv.html assets/cv/Nodari_Khomeriki_Senior_Product_Designer_CV.pdf
pdfinfo assets/cv/Nodari_Khomeriki_Senior_Product_Designer_CV.pdf | grep Pages   # უნდა იყოს 1

# Portfolio PDF (14 გვერდი, 1600×900)
python3 tools/resume/build_portfolio.py OUT_DIR assets/home/eyes/stage.jpg
node tools/resume/render.mjs OUT_DIR/portfolio.html assets/cv/Nodari_Khomeriki_Portfolio.pdf

# AI Lab-ის ქარდის სურათი (ლეპტოპის მოკაპი რეალური სქრინშოტით)
echo "slug https://url" > list.txt
node tools/lab_mockup/shoot.mjs list.txt SHOTS_DIR
python3 tools/lab_mockup/compose.py tools/lab_mockup/laptop.png SHOTS_DIR assets/lab
```

ამ კონტეინერის შენიშვნები:
- `/usr/local/bin/python3` (3.11) PIL-ს ვერ ტვირთავდა. build-ისთვის `/usr/bin/python3` (3.13) გამოვიყენეთ.
- Playwright: `/opt/node-tools/node_modules/playwright/index.mjs`.
- Chromium-ს proxy-ის CA-ები NSS-ში სჭირდება.

ტესტები: ავტომატური test suite **არ არსებობს**. შემოწმება ხელით ხდება: `python3 build.py` შეცდომის გარეშე უნდა დასრულდეს, შემდეგ Playwright-ის სქრინშოტები desktop-სა (1440) და მობაილზე (390).

## 1. მიზანი: რას ვაკეთებდით და რატომ

ნოდარი ხომერიკის (Senior Product Designer, UX/UI, თბილისი) პერსონალური პორტფოლიოა. მიზანია სამუშაოს პოვნა: საერთაშორისო Enterprise B2B SaaS, fintech და დიზაინ სისტემების როლები, remote ან relocation-ით. რეკრუტერისა და ATS-ის ფილტრი უნდა გაიაროს. სესიაში ვაკეთებდით:
- Cowork-იდან გადმოტანილი პროექტის მიღებას, ინსტრუქციების `CLAUDE.md`-ში ჩაწერას და `main`-ში გადატანას;
- საიტის ვიზუალური ბაგების, მობაილ ვიუს და სურათების ხარისხის გასწორებას;
- AI Lab-ის შევსებას ახალი პროექტებით, ფილტრებით, ლეიბლებით და რეალური სქრინშოტების მოკაპებით;
- ATS-ზე მორგებული ერთგვერდიანი CV-ისა და Portfolio PDF-ის შექმნას და საიტზე ჩამოსატვირთად დადებას;
- ქეისების გამაგრებას რეალური, საჯარო და დადასტურებული ციფრებით: syniotec-ის საიტიდან, RAM-ის connector-იდან და Figma-დან;
- დიზაინ სისტემის ცალკე ქეისის შექმნას Figma-ს ბიბლიოთეკიდან;
- ყველა ტექსტის გამართვას და სიმართლესთან შესაბამისობას: ხელით კოდის წერის მტკიცებების ამოღებას და LinkedIn-თან სინქრონს;
- LinkedIn-ის About-ის, სათაურისა და განაცხადის პასუხის („how you use AI“) დაწერას. ეს ტექსტები მხოლოდ ჩატში დაიწერა, repo-ში არ არის.

## 2. რა გაკეთდა

**გვერდები** (`build.py` → `PAGES`): `/` (home), `/work/`, `/work/<slug>/` (33 ქეისი), `/lab/`, `/experience/`, `/contact/`, `404.html`.

**ფუნქციები და ეკრანები:**
- **Favicon:** Kling-ის თვალი `#FF005C` ფერის ირისით (`assets/favicon*`, `tools/build_favicon.py`).
- **AI Lab** (`/lab/`):
  - 31 ჩანაწერი;
  - ფილტრები `LAB_CATS`: Live business, Landing, Website, Game, SaaS, Dashboard, E-commerce, Tools;
  - ლეიბლები „Live business“ და „In progress“ სქრინშოტის კუთხეში;
  - ყველა ქარდზე ლეპტოპის მოკაპია რეალური სქრინშოტით (`assets/lab/<slug>.jpg`, 1200×600);
  - ბოლოს დამატებული: Hadal House (Live business), MyPoker.ge, PostCraft AI, Two Hearts და სხვა.
- **/work:**
  - ბარათები სრულ ფერშია: grayscale და მუქი gradient ამოღებულია;
  - ფილტრების რიგი: Fintech, SaaS, Mobile, AI, Data viz, Design system, E-commerce, Brand & Web;
  - 5 ქავერი მუქი ფონიდან `#e2e2e2`-ზე გადავიდა (syniotec-sam-mobile, syniotec-ram-mobile, halyk-onboarding, halyk-open-banking, neuro-pilot).
- **ქეისები:**
  - ღია ფონიანი device cover-ები აღარ ბნელდება (`is-light`, build.py-ის `is_light()`);
  - ბრაუზერისა და ტელეფონის ჩარჩოები დაიხვეწა;
  - Outcome-ში ციფრების ზოლი დაემატა (`metrics` + `metrics_note` cases.py-ში).
- **SAM-ის ქეისი:**
  - STRABAG: 12,000+ თანამშრომელი, 6-წლიანი ხელშეკრულება, 13 დირექცია;
  - Stehnle: 45% დაზოგილი დრო ინსპექციებზე;
  - A/B ტესტით დადასტურებული ნავიგაციისა და მოთხოვნების რედიზაინი;
  - ლინკი Design System-ის ქეისზე.
- **RAM-ის ქეისი:**
  - HOCH: 8,000+ ერთეული, ციტატა ERP-ზე;
  - rental-მოდელი: ხელშეკრულების 5 ტიპი, პროდუქტის 4 ტიპი;
  - ბუღალტრული სინქრონიზაცია.
- **ახალი ქეისი `/work/syniotec-ds/`:**
  - syniotec-ის Design System, 8 გადაწყვეტილება, Figma-დან ამოღებული სურათებით (`assets/projects/syniotec-ds/01–08.jpg`);
  - ქავერი ოთხი ფრაგმენტისგან აწყობილი collage-ია (`assets/projects/syniotec-ds.jpg`).
- **Contact:**
  - 5 ბარათი Kling-ის თვალიანი არსებებით (`assets/contact/*.webp`, wrapper: `tools/contact_icons.py`, source: `tools/contact-icons-source.png`);
  - ↗ და ↓ ისრები აღარ არის;
  - ბარათი „CV & portfolio“ ორი ჩამოსატვირთი ლინკით;
  - ელფოსტა `@`-ის შემდეგ იჭრება.
- **/experience:**
  - ღილაკები „Download CV · PDF“ და „Download portfolio · PDF“;
  - ხანგრძლივობა ავტომატურად ითვლება (`live_span()`);
  - ახალი სექცია Tools (`cv.py` → `TOOLS`).
- **PDF-ები:**
  - `tools/resume/cv.html`: v3, ATS, ერთი გვერდი, Inter + Martian Mono;
  - `tools/resume/build_portfolio.py` + `portfolio.css`: 14 გვერდი, 16:9;
  - Portfolio PDF-ის ქავერზე 3 რეალური პროექტია და ერთი პატარა არსება, ბოლო გვერდზე კონტაქტები და AI Lab-ის მოკლე ზოლი.
- **SEO** (სხვა სესიიდან, მაგრამ `main`-შია):
  - canonical `www`-ზე;
  - Person JSON-LD, `sitemap.xml`, `robots.txt`;
  - IndexNow key ფაილი repo-ს ძირში (Bing, Yandex);
  - CreativeWork + BreadcrumbList JSON-LD ყველა ქეისზე.

**მნიშვნელოვანი ფაილები და საქაღალდეები:**
```
build.py          გენერატორი: NAV, PROJECTS, SERVICES, STEPS, CAPS, page_* ფუნქციები, PAGES, V (cache-buster, ახლა "236"),
                  SITE, EMAIL, PHONE, CV_URL, PORTFOLIO_URL, LAB_CATS, live_span(), is_light()
cases.py          CASES — ქეისი თითო slug-ზე (headline, sub, role, timeline, team, challenge, insight, solution.decisions,
                  outcome, reflection, metrics, metrics_note, shots, cover)
lab.py            LAB — AI Lab (slug, added, status, business, title, kind, cats, blurb, live, stack, ai, notes)
cv.py             ROLES, EDUCATION, CERTS, LANGUAGES, TOOLS — /experience-ისთვის, LinkedIn-იდან გადატანილი
assets/css/glass.css   ყველა სტილი; ახალი override-ები ბოლოშია, კომენტარით "/* vNNN · ... */"
assets/projects/<slug>.jpg და <slug>/NN.jpg   ქეისების სურათები (decisions-ს ფაილის სახელის რიგით ავსებს)
assets/lab/<slug>.jpg   AI Lab-ის ქარდები
assets/cv/        ორივე PDF
assets/home/eyes/stage.jpg   ჰეროს პირველი კადრი (#EBEBEB ფონი), PDF-ის თვალები აქედან იჭრება
tools/            pipeline-ები (არ დეპლოიდება, .vercelignore)
vercel.json       clean URLs, trailing slash, cache headers, redirects (/craft→/lab, /cv, ძველი CV-ის სახელი, ძველი ქეისის URL-ები)
CLAUDE.md         პროექტის წესები (ქართულად პასუხი, golden rules)
```

**ბოლო commit-ები (`main`):**
- `4fe6835` SEO: CreativeWork + BreadcrumbList JSON-LD (#28)
- `03f937b` IndexNow key file
- `4ef25fd` SEO: canonical www, Person JSON-LD, sitemap, robots
- `e59c4ac` Marketcolor-ის თანამდებობა (#27)
- `da3cbfa` Tools (#26)
- `9fc9a39` Honest skills (#25)
- `9f974aa` Design system-ის ქეისი (#24)
- `e69f9ae` Halyk 2021 / Smart Asset Manager (#23)
- `fcc9737` Portfolio PDF v2 (#22)
- `b6771ad` PDF builder (#21)
- `45b1152` SAM/RAM-ის ციფრები (#20)
- `bf4b34f` Two Hearts (#19)
- `404f69a` / `3c3dcb4` Hadal House (#18/#17)
- `cd5b238` contact-ის აიქონები (#16)
- `ca186ab` work-ის სურათები (#15)
- `3d21a36` AI Lab-ის მოკაპები (#14)

## 3. გადაწყვეტილებები და მიზეზები

**მფლობელის წესები და პრეფერენციები:**
- ნოდარისთან ყოველთვის **ქართულად** და მოკლედ. კოდი, ფაილებისა და პროდუქტების სახელები ინგლისურად.
- **კონტენტი არასდროს უნდა დაიკარგოს:** ქეისები, lab-ის ჩანაწერები, CV-ის მონაცემები. მხოლოდ UI იცვლება, თუ კონტენტის შეცვლა ცალკე არ ითხოვა.
- **დაგენერირებული HTML ხელით არასდროს.** ჯერ `build.py`, `cases.py`, `lab.py` ან `cv.py`, მერე `python3 build.py`.
- **`V` უნდა გაიზარდოს** `build.py`-ში, როცა CSS, JS ან ჩანაცვლებული სურათები იცვლება. assets ერთი წლით `immutable` cache-ით მიეწოდება.
- **ციფრები და მეტრიკები არასდროს მოიგონო.** მხოლოდ საჯარო წყაროდან ან ფაილიდან დადასტურებული. ციფრი პროდუქტზე წერია და არა როგორც პირადი შედეგი („figures describe the product the team built“).
- **ფერთა პალიტრა არ იცვლება:** `#EBEBEB` (ფონი), `#3F3F3F` (ტექსტი), `#FF005C` (ერთადერთი აქცენტი), `#212121` (მუქი ზოლები), `#1A1A1A` (footer). ახალი აქცენტის ფერი არ ემატება.
- **ბრენდი „Everyone's watching“:** ფოტორეალისტური თვალიანი არსებები (Kling), პატარა „შემზარავი“ თვალები მთელ საიტზე.
- **↗ ისრები არ მოსწონს** („AI სტილია, დიზაინერები ასე არ აკეთებენ“). ამოღებულია ყველგან.
- **სიმართლე უპირველესია:** ნოდარი front-end კოდს ხელით **არ წერს**. აწყობს AI-ით (Claude Code). ამიტომ „hand-built front-end“, HTML/CSS/JavaScript/GSAP ყველგან ამოღებულია, სერვისს ჰქვია „Web & brand“.
- **Kling-ის ყოველი job ფასიანია:** საცდელი job-ები არ ეშვება. რაც შეიძლება ერთ job-ში უნდა მოხვდეს (მაგ.: 5 contact-ის აიქონი ერთ რენდერში).
- PDF-ში **1–2 პატარა თვალი**, არა ბევრი დიდი. AI Lab PDF-ში მხოლოდ მოკლე სექციაა ლინკით.
- სამუშაო პროცესი: ყოველი ცვლილება PR-ით და squash merge-ით `main`-ში, შემდეგ live საიტის შემოწმება.

**ტექნიკური გადაწყვეტილებები და მიზეზები:**
- **Lab-ის სურათები:** რეალური სქრინშოტი Kling-ის green-screen ლეპტოპში. გენერირებული სურათები „მახინჯი“ იყო და საიტს არ შეესაბამებოდა.
- **Work-ის ბარათები სრულ ფერში:** grayscale-ის გამო 32 პროექტი ერთნაირ ნაცრისფერ ლაქას ჰგავდა.
- **მუქი ქავერები `#e2e2e2`-ზე:** ღია საიტზე მძიმედ ჩანდა. დიზაინი თვითონ არ შეცვლილა, მხოლოდ ფონი გადაიღება (GrabCut-ის გარეშე, flood-fill + edge unmixing).
- **CV:**
  - ATS-ის გამო: ერთი სვეტი, letter-spacing 0, ligatures გამორთული, დეფისიანი სიტყვები `.nw`-ში;
  - ამერიკული წერა (visualization). საიტი ბრიტანულ წერაზეა (visualisation, colour).
- **ERP-ის ფორმულირება:** „ERP-integrated B2B SaaS“ და არა „ERP designer“. syniotec SAP-ის ან Odoo-ს ტიპის ERP არ არის, მაგრამ კლიენტების ERP-ს უერთდება.
- **SAM-ის სახელი:** „Smart Asset Manager“, syniotec-ის საიტის მიხედვით. აპის სქრინშოტზე „Software Asset manager“ წერია.
- **Halyk Open Banking:** წელი 2021, LinkedIn-ის მიხედვით (UX Consultant, Apr 2020 – Oct 2021).
- **Marketcolor:** „User Interface Designer“, LinkedIn-ის მიხედვით.
- **RAM connector:** მისი ციფრები არ გამოიყენება. იქ სატესტო ანგარიშია (კლიენტები „13.06“, „Dj dzroxa“), რეალური ბიზნესი არ არის.
- **Design System-ის ქეისი:** `shots="plain"`, რადგან portrait სურათები სხვაგვარად phone-ის ჩარჩოში მოხვდებოდა. ტექსტში მხოლოდ Figma-ში ხილული ფაქტებია. RAM არ არის ნახსენები, რადგან Figma-ში მხოლოდ SAM-ის layout ჩანს.
- **AI Lab-ის ლეიბლები** სქრინშოტის კუთხეშია: h2-ში inline ლეიბლები ცუდად იშლებოდა.
- **`live_span()`:** /experience-ის ხანგრძლივობები ხელით იყო ჩაწერილი და ძველდებოდა.

## 4. ტექნიკური დეტალები

**არქიტექტურა:**
- `build.py` კითხულობს `cases.py`, `lab.py` და `cv.py`-ს და `PAGES`-ის მიხედვით წერს ყველა `index.html`-ს.
- ქეისის გვერდს `page_case(idx)` აწყობს `PROJECTS`-ის რიგით. prev/next ბმულებიც ამ რიგიდან მოდის.
- `PROJECTS`-ის ჩანაწერის ფორმატი: `(slug, title, badge, "Tag|Tag", note)`.
- ქეისის cover:
  - ჩვეულებრივ device cover-ია (ტელეფონი ან ლეპტოპი blur-იან ფონზე, `device_for()` portrait/landscape-ით ირჩევს);
  - `cover="card"`-ით ფართო presentation-ია;
  - ღია ფონზე `is-light`.
- `decisions[]`-ის სურათის სლოტები `assets/projects/<slug>/`-ის ფაილებით ივსება, სახელის რიგით.
- `metrics=[(value, label, source)]` Outcome-ში `.cmetrics` ზოლს ხატავს.
- `vercel.json`: `/assets/{css,js,fonts,projects,lab,video}` → `max-age=31536000, immutable`. `assets/cv` და HTML `must-revalidate`-ით. redirect-ები ძველი URL-ებისთვის.
- `.vercelignore`: `*.py`, `tools/`, `README.md`, `CLAUDE.md` არ დეპლოიდება.

**დიზაინ ტოკენები (საიტი):** ground `#EBEBEB`, text `#3F3F3F`, accent `#FF005C`, dark bands `#212121`, footer `#1A1A1A`. ბარათები ღია თემაში `#f4f4f4`/`#fff`. ტიპოგრაფიის დეტალები `glass.css`-შია (Poppins-ის მსგავსი display და mono ეტიკეტები). ზუსტი font stack: უცნობია, `glass.css`-ში ნახე.

**syniotec-ის Design System** (Figma, ქეისის შინაარსი):
- **ფერები:**
  - Primary: Candy Apple `#FF1900`;
  - Secondary: Dark Sienna `#411817`, Jet `#343434`, Silver Chalice `#A7B0B3`, Amber `#fe7d00`, Dodger Blue `#459AF7`, Xanthous `#F4B642`;
  - Neutrals: Eerie Black `#151515`, Cultured `#F1F1F1`, Misty Rose `#FFE7E5`, Snow `#FFFCFC`, Smoke `#FBFBFB`;
  - Status: Error Vermilion `#EC0808`, Pending Honey `#FFB30F`, Success Mantis `#71C562`, Disabled Gray X `#B9B9B9`.
- **ტიპოგრაფია:** ABC Favorit Expanded და Montserrat, წონები 400/500/600/700, ზომები 10–28 px.
- **კომპონენტები:**
  - ღილაკები: 6 state × 3 ზომა × 0/1/2 აიქონი;
  - სტატუსი: 4 ზომა × 7 state;
  - data sheet: დიდი სტრიქონი 56 px, default და small.

**ინტეგრაციები და ინსტრუმენტები:**
- **Vercel:** auto-deploy `main`-იდან.
- **Kling MCP** (`kling-image-v3_0_omni`, image_to_image):
  - favicon;
  - lab-ის ლეპტოპი (`tools/lab_mockup/laptop.png`, ეკრანის bbox x0=757, y0=326, W=1194, H=780);
  - contact-ის არსებები.
- **Figma MCP:** Design System-ის წაკითხვა. ფაილში არაფერი შეცვლილა.
- **syniotec_RAM MCP:** მხოლოდ წაკითხვა, სატესტო tenant.
- **GitHub:** `gh api` REST-ით (PR create/merge).
- **Playwright:** სქრინშოტები და PDF.

**Lab-ის ჩანაწერები ლეიბლებით:**
- Live business: hadal-house, postcraft-ai, giftly, wedding-platform (Two Hearts), my-toolkits, myclacks, belly-bell.
- In progress: postcraft-ai, lust-photography, uxaudit-ai, giftly, wedding-platform.

## 5. რა დარჩა და ცნობილი პრობლემები

- **საიტის დამძიმება (დაუსრულებელია):**
  - `assets/home/preload-eyes.mp4` დაახლოებით 2.75 MB-ია. ტესტში crf27 ≈ 0.94 MB გამოვიდა და ბოლო კადრის ფონი (236) ემთხვეოდა, მაგრამ **ჩანაცვლება არ გაკეთებულა**.
  - დიდი JPG-ებია შესაკუმშად: `asorti.jpg` დაახლოებით 657 KB, `tichera/04.jpg` დაახლოებით 692 KB, `atmos-2`.
  - `glass.css` 192 KB-ია.
- **Syniotec Mobile-ის ქავერები:** ტელეფონების ზედა კუთხეებში კიდე ოდნავ დაკბილული დარჩა.
- **Contact-ის აიქონები:** კონვერტი და CV-ის ფურცელი თვალს ნაწილობრივ ფარავს. ნოდარს შევთავაზეთ ხელახალი გენერაცია, პასუხი არ ყოფილა.
- **Design System-ის ქეისი:** უცნობია, RAM-იც ამავე ბიბლიოთეკაზეა თუ არა. შეკითხვა ღიაა.
- **Brand:** „Web & brand“ დატოვებულია. თუ ნოდარი ბრენდინგს საერთოდ არ აკეთებს, ამოსაღებია (ღია შეკითხვა).
- **ღია შეკითხვები:**
  - Higgsfield-ის გამოყენება უცნობია, ამიტომ AI-ის პასუხიდან ამოღებულია;
  - CV-ში Deutsche Bank, Barclays და VEON-ის დამსაქმებლის მითითება (freelance via?) უცნობია;
  - relocation-ის დეტალები უცნობია.
- **LinkedIn** (ნოდარმა თვითონ უნდა შეასწორებინოს, ჩვენ წვდომა არ გვაქვს):
  - About: მოკლე ვერსია ჩატში მივეცით. ჩასვა თუ არა, უცნობია;
  - Featured-ში CV, Portfolio PDF და საიტი;
  - Freelance-ის აღწერიდან „hand-built front-end“-ის ამოღება;
  - ტექსტის წვრილმანები: Mult-ის bullet პატარა ასოთი, Marketcolor-ში ორმაგი სფეისი, Ori Nabiji-ში „responsibility's is“ და „Georgia,Tbilisi“, Crynet-ში „ICO's“.
- **ბრენჩი `seo/case-study-schema-2026-12-01`** merged-ია და წასაშლელია. ავტორი სხვა სესიაა.
- `CAPS` სია `build.py`-ში არსად არ რენდერდება (unused).
- `tools/resume/cv-onepage.html` ალტერნატიული ვერსიაა და საიტზე არ არის. Tools და front-end-ის ცვლილებები მასში **არ შესულა**.
- Kling-ის კრედიტების ნაშთი: უცნობია. ბოლოს ცნობილი იყო დაახლოებით 686.

## 6. ტერმინები და ბიზნეს-ლოგიკა

- **syniotec:** ნოდარის მთავარი დამსაქმებელი (Senior User Experience Designer, Jul 2021 – Present). ბრემენის IoT/SaaS კომპანია სამშენებლო სფეროსთვის.
- **SAM (Smart Asset Manager):** სამშენებლო კომპანიების პლატფორმა. მოიცავს პროექტებს, ტექნიკას, პერსონალს, ბრიგადებს (crews), საწყობებს, დისპეჩინგს და სახელოსნოს. მოდულია 6, ობიექტის ტიპი 8.
- **RAM (Rental Asset Manager):** ტექნიკის გაქირავების კომპანიების პლატფორმა. მოიცავს bookings-ს, planning board-ს, fleet-ს, items-ს, handover protocol-ს და ინვოისებს.
  - ხელშეკრულების ტიპები: RENT, RENT_TO_OWN, SUB_RENTAL, RENT_WITH_PERSONNEL, INTERNAL_RENT.
  - პროდუქტის ტიპები: EQUIPMENT, PERSON, SERVICE, INVENTORY.
- **Handover protocol:** ტექნიკის გადაცემისას მდგომარეობის ჩაწერა ფოტოთი და ხელმოწერით. AI ფოტოდან კითხულობს საწვავს, სისუფთავესა და დაზიანებას, ოპერატორი ადასტურებს.
- **Overuse:** ხელშეკრულებაზე მეტი საათის გამოყენება, telematics-ით იზომება.
- **Off-hire / partial return:** ხელშეკრულების დროებით შეჩერება და ინვენტარის ნაწილობრივი დაბრუნება.
- **KW (Kalenderwoche):** კალენდარული კვირა. გერმანული მშენებლობა კვირებით გეგმავს.
- **AEMP 2.0:** მწარმოებლისგან დამოუკიდებელი ტექნიკის მონაცემების გაცვლის სტანდარტი.
- **VDBUM:** გერმანული ასოციაცია. მისი ინსპექციის პროტოკოლები SAM-შია.
- **საჯარო ციფრები** (syniotec.com/customers და STRABAG-ის case, 2026):
  - STRABAG: 12,000+ თანამშრომელი SAM-ში, 6-წლიანი ხელშეკრულება, 13 დირექცია;
  - HOCH: 8,000+ ერთეული RAM-ში;
  - Stehnle: 45% დროის დაზოგვა ინსპექციებზე.
- **AI Lab:** ნოდარის მიერ AI-ით (Claude Code და სხვა) აწყობილი პროექტები. „Live business“ ნიშნავს რეალურ დომენს, მომხმარებლებს ან შემოსავალს.
- **„Everyone's watching“:** ბრენდის კონცეფცია. ყურადღებაა პროდუქტი, თვალიანი არსებები მისი სიმბოლოა.
- **ATS (Applicant Tracking System):** რეკრუტინგის სისტემები, რომლებიც CV-ს ავტომატურად კითხულობენ. ამიტომ CV ტექსტური, ერთსვეტიანია და keyword-ებით.
