PROMINANCE HOMEPAGE - WORDPRESS SETUP (WPBakery Page Builder)
=============================================================

WHAT IS IN THIS FOLDER
  prominance-home.html   The WordPress code. Paste this into WordPress.
  images/                The photos the code loads. Upload these to WordPress.
  preview.html           Open in a browser to see the page on your computer. Do not upload it.
  build-wordpress.py     Rebuilds this folder after the website files change. Do not upload it.

You need a WordPress ADMINISTRATOR login. Other roles have scripts removed when they save.


THIS BUILD IS THE FIRST SCREEN (HERO) ONLY
  The Prominance logo is at the top. No menu links, no other sections, no form and no footer.
    * The uPVC side opens        https://prominance.com/upvc-windows/
    * The Aluminium side opens   https://uniframe.com/
      (set in SIDE_PAGES at the top of build-wordpress.py; the website itself uses the two Vercel sites)
    * The page uses the browser's normal scrolling. The first screen fills the window, so there is
      something to scroll to only when you add more rows below it in WPBakery.
  To build the full page again (menu, all sections, form, footer), set HERO_ONLY = False at the
  top of build-wordpress.py and rebuild. The notes marked FULL PAGE below then apply.


STEP 1 - IMAGES
  Nothing new to upload for the first screen. Its six photos are already at
        https://prominance.com/wp-content/uploads/2026/11/
        pws-hero2-bg-home.jpg, pws-hero2-bg-alu.jpg, pws-hero2-bg-upvc.jpg,
        pws-hero2-srk-open.webp, pws-hero2-srk-alu-6005.webp, pws-hero2-srk-upvc-6089.webp
  Do not rename or delete them, or they will disappear from the page.

  One optional file is missing there: pws-hero-logo.png. It is not shown on the page; it is only
  the company logo in the search-engine data.

  FULL PAGE: also upload pws-factory-campus.jpg (the colour-graded factory photo). Until then the
  page shows the ungraded copy already on the site (pws-factory.jpeg).

  When you upload any new photo, click it in the Media Library and check its "File URL":
  WordPress chooses the folder, and adds "-1" to a name that already exists. The code must match
  it exactly (IMAGE_URL at the top of build-wordpress.py).


STEP 2 - PUT THE CODE ON THE PAGE
  If you already have the page (for example /window-systems/):
    1. Open it in WPBakery and click the pencil on the "Raw HTML" element.
    2. Open prominance-home.html in Notepad, press Ctrl+A, then Ctrl+C.
    3. Click in the box, press Ctrl+A (so the old code is replaced), then Ctrl+V.
    4. Save changes, then Update the page.

  For a new page:
    1. Pages > Add New, then click "Backend Editor" to open WPBakery.
    2. Add a Row. Click the pencil icon on the ROW (not the column) and set
          Row stretch:  Stretch row and content (no paddings)
       Save changes. Do not add a CSS animation to the row or column.
    3. Inside the row, click + and choose the "Raw HTML" element.
    4. Delete the sample code in its box, paste the code as above, and Save changes.
    5. In the page options of your theme, turn off the header, footer, page title and sidebar, or
       choose its blank / full-width template.

  Use Raw HTML only. A Text Block changes the code and the page will break.
  WPBakery stores Raw HTML in an encoded form, so you will see a long string of letters in
  WordPress's plain text view. That is normal. Do not edit it there.


AFTER EVERY SAVE: THE CACHE
  prominance.com keeps saved copies of its pages, so visitors may not see a change straight away.
    * To check your own change, add ?v=2 to the end of the page address (use a new number each time).
    * For visitors, the server's cache has to be cleared (it answers with "x-proxy-cache: HIT"). If
      you have no hosting access, ask whoever manages or pays for the hosting.
    * Purging W3 Total Cache is unlikely to help: the page source says it does not cache secure
      (https) pages.
    * A page address that nobody has opened before has no saved copy. The homepage address cannot be
      changed this way, so it needs the server cache cleared.


STEP 3 - CHECK BEFORE PUBLISHING
    Use "Preview" and check the page there, not in WPBakery's editor.
    Check: photos load, hover left and right (tap the buttons at the bottom on a phone), both
    "Explore variants" buttons, and no sideways scrolling.

STEP 4 - GO LIVE
    1. Publish the page.
    2. Settings > Reading. Note which page is selected as Homepage now, so you can switch back.
       Choose "A static page" > Homepage: your page, and save.
    3. Clear the cache in your caching plugin, hosting panel and CDN (if you use them).
    4. Open your site in a private / incognito window, and on a real phone.

    To undo: Settings > Reading > choose the old homepage again.


BEFORE YOU GO LIVE
  * The first screen has no menu, phone number or enquiry form. As a homepage, it leads visitors
    only to the two sites above (plus whatever your theme or plugins add, such as the Call /
    Enquire bar).
  * FULL PAGE: THE ENQUIRY FORM IS NOT CONNECTED. Nothing a visitor types is sent or saved. When
    they press "Request a callback" the page asks them to phone 1800 833 4500 instead. This
    includes the "I'm interested in a dealership" checkbox.
  * FULL PAGE: mobile numbers of 10 digits are accepted, also with a 0 or +91 in front (removed
    before sending). The service you connect should still check the number itself.
  * FULL PAGE: the menu and footer link to pages that already exist on prominance.com:
        About, About us            /about-prominance/
        Why us                     /about-prominance/why-choose-prominance-upvc/
        Products, Our products     /upvc-windows/      (uPVC only)
        Get a Free Quote,
        Contact us                 /prominance-contact-us/
        Downloads                  /prominance-upvc-windows-downloads/
        Privacy & Cookies Policy   /privacy-cookies-policy/
        Terms & Conditions         /terms-conditions/
    To change them, edit PAGE_LINKS, WHY_PAGE, CONTACT_PAGE or FOOTER_LINKS at the top of
    build-wordpress.py. "Our locations" is edited in the "LOCATIONS" block of index.html.


MADE FOR YOUR THEME (EasyWeb) - already inside the code, nothing to set up
  * Overrides the theme styles that change fonts and spacing.
  * On phones, keeps the uPVC / Both / Aluminium buttons above your Call / Enquire bar.
  * Moves the hover hint clear of your chat button.


SEARCH ENGINE SETTINGS (enter these in your SEO plugin, such as Yoast or Rank Math)
  Title:        uPVC & Aluminium Windows and Doors in India | Prominance Window Systems
  Description:  Prominance makes multi-chambered uPVC and slim aluminium windows and doors in
                Coimbatore for Indian homes. Peace of mind or piece of art — get a free quote.
  Company data for search engines is already inside the page. If your SEO plugin also adds
  company data, keep only one.


IF SOMETHING LOOKS WRONG
  * Only the theme header, page title and footer show, or your latest change is missing: you are
    seeing a saved copy. Follow "AFTER EVERY SAVE: THE CACHE" above.
  * Raw HTML element missing, or the page is blank or has no effects after saving: you need an
    administrator account that is allowed to add unfiltered HTML. On a WordPress multisite
    network this is usually only the Super Admin.
  * Saving fails or shows "403 Forbidden": a security plugin or the host's firewall may be
    blocking the scripts. Ask your host to allow this save.
  * White space around the page: set the theme's content padding for this page to zero.
  * Translation plugins (such as WPML) can drop Raw HTML. Check translated pages separately.
  * Photos missing: check that the files are still at the address in Step 1.
  * Hover not working: in your caching or speed plugin, stop it from combining, minifying or
    delaying the JavaScript on this page, then clear the cache.
  * The page also loads fonts from Google Fonts.


AFTER CHANGING THE WEBSITE FILES
  Run:  python wordpress/build-wordpress.py
  Then paste the new prominance-home.html over the old code in the Raw HTML element, and upload
  any new images.
  Do not edit prominance-home.html by hand if you plan to rebuild; the rebuild replaces it.
