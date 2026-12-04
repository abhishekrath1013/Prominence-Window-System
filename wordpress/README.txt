PROMINANCE HOMEPAGE - WORDPRESS SETUP (WPBakery Page Builder)
=============================================================

WHAT IS IN THIS FOLDER
  prominance-home.html   The complete homepage code (design, scripts, content). Paste this into WordPress.
  images/                The photos the page loads, plus the logo file. Upload these to WordPress.
  preview.html           Open in a browser to see the page on your computer. Do not upload it.
  build-wordpress.py     Rebuilds this folder after the website files change. Do not upload it.

You need a WordPress ADMINISTRATOR login. Other roles have scripts removed when they save.


STEP 1 - IMAGES
  UPLOAD 1 NEW FILE from the images folder (Media > Add New):
        pws-factory-campus.jpg      the colour-graded factory photo
  Then click it in the Media Library and check that its "File URL" is
        https://prominance.com/wp-content/uploads/2026/11/pws-factory-campus.jpg
  If the address is different, change the code to match (rename or IMAGE_URL folder in
  build-wordpress.py) and rebuild.
  Until it is uploaded, the page shows the ungraded copy already on the site (pws-factory.jpeg),
  so do not delete that one either. The original is kept in assets/originals/.

  All the other photos the page shows are already uploaded to
        https://prominance.com/wp-content/uploads/2026/11/
  This includes the two newest ones, pws-hero2-srk-alu-6005.webp (Aluminium slide and the picture
  beside the form) and pws-hero2-srk-upvc-6089.webp (uPVC slide). Nothing else is needed for them.

  One file is still missing: pws-hero-logo.png. It is not shown on the page; it is only the company
  logo in the search-engine data. If you upload it (Media > Add New), click it in the Media Library
  and check that its "File URL" is in the folder above. If not, change LOGO_URL at the top of
  build-wordpress.py and rebuild.

  When you upload any new photo later, check its "File URL" the same way: WordPress chooses the
  folder, and adds "-1" to a name that already exists. The code must match it exactly.
  Do not rename or delete the uploaded photos, or they will disappear from the page.


Do all of this on a NEW page, and keep your current homepage so you can switch back.

STEP 2 - CREATE THE PAGE IN WPBAKERY
    1. Pages > Add New. Title it "Home New".
    2. Click "Backend Editor" to open WPBakery.
    3. Add a Row. Click the pencil icon on the ROW (not the column) and set
          Row stretch:  Stretch row and content (no paddings)
       Save changes. Do not add a CSS animation to the row or column.
    4. Inside the row, click + and choose the "Raw HTML" element.
    5. Delete the sample code in its box.
    6. Open prominance-home.html in Notepad, press Ctrl+A, then Ctrl+C. Click in the empty box,
       press Ctrl+V, and Save changes.
       Use Raw HTML only. A Text Block changes the code and the page will break.
    WPBakery stores Raw HTML in an encoded form, so you will see a long string of letters in
    WordPress's plain text view. That is normal. Do not edit it there.

STEP 3 - REMOVE THE THEME'S HEADER, FOOTER AND PAGE TITLE
    The page has its own menu and footer. In the page options of your theme (usually below the
    editor, or in a side panel), turn off the header, footer, page title and sidebar, or choose
    its blank / full-width template. The names differ between themes.
    Do NOT add CSS that hides every "header" or "footer": this page's own menu and footer use
    those tags and would disappear too.

AFTER EVERY SAVE: THE CACHE
  prominance.com keeps saved copies of its pages, so visitors may not see a change straight away.
    * To check your own change, add ?v=2 to the end of the page address (use a new number each time).
    * For visitors, the server's cache has to be cleared (it answers with "x-proxy-cache: HIT"). If
      you have no hosting access, ask whoever manages or pays for the hosting.
    * Purging W3 Total Cache is unlikely to help: the page source says it does not cache secure
      (https) pages.
    * A page address that nobody has opened before has no saved copy. The homepage address cannot be
      changed this way, so it needs the server cache cleared.


STEP 4 - CHECK BEFORE PUBLISHING
    Save Draft, then use "Preview". Check the page there, not in WPBakery's editor.
    Check: photos load, hover left and right on the first screen, the carousel tabs, the FAQ,
    the menu on a phone, and that there is no theme header, footer or sideways scrolling.

STEP 5 - GO LIVE
    1. Publish the page.
    2. Settings > Reading. Note which page is selected as Homepage now, so you can switch back.
       Choose "A static page" > Homepage: Home New, and save.
    3. Clear the cache in your caching plugin, hosting panel and CDN (if you use them).
    4. Open your site in a private / incognito window, and on a real phone.

    To undo: Settings > Reading > choose the old homepage again.


BEFORE YOU GO LIVE
  * THE ENQUIRY FORM IS NOT CONNECTED. Nothing a visitor types is sent or saved. When they press
    "Request a callback" the page asks them to phone 1800 833 4500 instead. This includes the
    "I'm interested in a dealership" checkbox: its answer is not delivered anywhere yet. Ask your developer to
    connect it to your CRM or form service.
  * Mobile number rule (already working in the browser): 10 digits are accepted. A 0 or +91 in front
    is also accepted and removed. Anything else, such as 11 digits not starting with 0, is refused.
    The number is cleaned before the point where the form will send it, so the connected service will
    receive only the 10 digits. The service should still check the number itself.
  * "Our locations" above the footer links to the 38 city pages already on prominance.com. To change
    the list, edit the "LOCATIONS" block in index.html and rebuild.
  * The menu and footer link to pages that already exist on prominance.com:
        About, About us            /about-prominance/
        Why us                     /about-prominance/why-choose-prominance-upvc/
        Products, Our products     /upvc-windows/      (uPVC only)
        Get a Free Quote,
        Contact us                 /prominance-contact-us/
        Downloads                  /prominance-upvc-windows-downloads/
        Privacy & Cookies Policy   /privacy-cookies-policy/
        Terms & Conditions         /terms-conditions/
    To change them, edit PAGE_LINKS, WHY_PAGE, CONTACT_PAGE or FOOTER_LINKS at the top of
    build-wordpress.py and rebuild.
    "Learn more" and "Still have a question? Talk to us" scroll to the form on this page.
  * On the first screen, the uPVC side opens https://prominance.com/upvc-windows/ and the
    Aluminium side opens https://uniframe.com/ (set in SIDE_PAGES at the top of build-wordpress.py;
    the website itself uses the two Vercel sites).


MADE FOR YOUR THEME (EasyWeb) - already inside the code, nothing to set up
  * Overrides the theme styles that squeezed the menu, forced its own fonts, and stopped the first
    screen and the "Why us" section from staying in place while scrolling.
  * On phones, keeps the uPVC / Both / Aluminium buttons above your Call / Enquire bar.
  * Moves the hover hint clear of your chat button.


SEARCH ENGINE SETTINGS (enter these in your SEO plugin, such as Yoast or Rank Math)
  Title:        uPVC & Aluminium Windows and Doors in India | Prominance Window Systems
  Description:  Prominance makes multi-chambered uPVC and slim aluminium windows and doors in
                Coimbatore for Indian homes. Peace of mind or piece of art — get a free quote.
  Company and FAQ data for search engines is already inside the page. If your SEO plugin also adds
  company data, keep only one.


IF SOMETHING LOOKS WRONG
  * Only the theme header, page title and footer show, or your latest change is missing: you are
    seeing a saved copy. Follow "AFTER EVERY SAVE: THE CACHE" above.
  * Raw HTML element missing, or the page is blank or has no effects after saving: you need an
    administrator account that is allowed to add unfiltered HTML. On a WordPress multisite
    network this is usually only the Super Admin.
  * Saving fails or shows "403 Forbidden": a security plugin or the host's firewall may be
    blocking the scripts. Ask your host to allow this save.
  * White space around or below the page: set the theme's content padding for this page to zero.
  * The first screen scrolls away instead of staying in place: check that the newest
    prominance-home.html is in the Raw HTML element, then clear the cache.
  * Translation plugins (such as WPML) can drop Raw HTML. Check translated pages separately.
  * Photos missing: check that the files are still at the address in Step 1.
  * Hover, menu or carousel not working: in your caching or speed plugin, stop it from combining,
    minifying or delaying the JavaScript on this page, then clear the cache.
  * Theme header or a page title still showing: see Step 3.
  * The page also loads fonts from Google Fonts. It uses the browser's normal scrolling.


AFTER CHANGING THE WEBSITE FILES
  Run:  python wordpress/build-wordpress.py
  Then paste the new prominance-home.html over the old code in the Raw HTML element, and upload
  any new images.
  Do not edit prominance-home.html by hand if you plan to rebuild; the rebuild replaces it.
