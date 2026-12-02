/*
 * SMSPort Studio: blur private data before taking a docs screenshot.
 *
 * Paste into the page (Chrome DevTools console, Claude in Chrome
 * javascript_tool, or Playwright page.evaluate) on any SMSPort screen.
 * Default: blur ALL text in the content area, except known interface words
 * (buttons, tabs, labels, times, dates). Re-applies every 250 ms, so React
 * re-renders can't undo it. Always blurs phone numbers and emails anywhere.
 *
 * Add interface words for a new screen:  window.__allow.add('My Button')
 * Prefer a clean demo workspace with fake data: then no blurring is needed.
 */
(() => {
  window.__allow = new Set([
    'Chats', 'shown /', 'unread', 'All', 'Open', 'Pending', 'Snoozed', 'Resolved', 'Unread',
    'Select all', 'Cancel', 'Tag', 'Tags', 'Assign', 'Resolve', 'Hot Lead', 'Warm Lead', 'Cold Lead',
    'Yesterday', 'Today', 'Summary', 'Unassigned', 'Normal', 'normal', 'Contact Info', 'Notes',
    'About', 'Phone', 'Lists', 'List', 'Added', 'Ready', 'Dashboard', 'Contacts', 'Settings', 'Send',
    'Close', 'Save', 'Status', 'Priority', 'Assignee', 'Email', 'Name', 'Source', 'Created', 'Updated',
    'Actions', 'Filters', 'Filter', 'Apply', 'Reset', 'Clear', 'Search', 'Import', 'Export', 'New',
    'Add', 'Edit', 'Delete', 'Next', 'Previous', 'Back', 'Done', 'Copy', 'Upload', 'Download',
    'Refresh', 'Templates', 'Owner', 'owner', 'Active', 'Inactive', 'Subscribed', 'Unsubscribed',
    'Photos & videos', 'Camera', 'Media library', 'Contact', 'Poll', 'Event', 'Document', 'Audio',
    'Send Template Message', 'Template', 'Preview', 'Sync WhatsApp Templates', 'Send Message',
    'Assign Conversation', 'Assign to me', 'Team Members', 'AI Chat Summary',
    'Internal only — never sent to customer', 'Regenerate', 'Bot Ready (Idle)', 'Conversation Details',
    'Type a message', 'Search or start a new chat', 'Select a Conversation', 'Yes', 'No', 'None',
  ]);
  window.__allowRe = /^([\d\s.,:%/+()-]{1,12}|\d{1,2} [A-Z][a-z]{2}( \d{4})?|\d{1,2}:\d{2}( ?[AP]M)?|\d+[smhd]|[•·|/–-]|\d{1,2}\/\d{1,2}\/\d{4}|(Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*, \d{1,2} [A-Z][a-z]{2} \d{4})$/;
  window.__blurRoots = ['main', '[role="dialog"]', '[role="menu"]', '[role="listbox"]', '[data-radix-popper-content-wrapper]'];

  window.__blurAll = () => {
    let st = document.getElementById('__docblur');
    if (!st) { st = document.createElement('style'); st.id = '__docblur'; document.head.appendChild(st); }
    st.textContent = '.__pii{filter:blur(6px)!important} .bg-chat-bubble{filter:blur(6px)!important}';
    document.querySelectorAll('button[aria-label="Open profile menu"]').forEach(b =>
      b.querySelectorAll('span,div').forEach(e => e.classList.add('__pii')));
    for (const sel of window.__blurRoots) document.querySelectorAll(sel).forEach(root => {
      const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let t;
      while ((t = w.nextNode())) {
        const s = t.textContent.trim(); const p = t.parentElement;
        if (!s || !p || p.closest('nav, button[aria-label], [role="tab"], th, label, h1, input, textarea')) continue;
        if (window.__allow.has(s) || window.__allowRe.test(s)) { p.classList.remove('__pii'); continue; }
        p.classList.add('__pii');
      }
    });
    const re = /(\+?\d[\d\s()-]{7,}\d)|([\w.+-]+@[\w-]+\.[\w.-]+)|^To:\s*\S/;
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let t;
    while ((t = w.nextNode())) {
      const p = t.parentElement;
      if (p && re.test(t.textContent.trim()) && !p.closest('nav')) p.classList.add('__pii');
    }
  };
  clearInterval(window.__blurTimer);
  window.__blurTimer = setInterval(window.__blurAll, 250);
  window.__blurAll();
  return 'docs blur on';
})();
