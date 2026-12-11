

import { createClient } from '@supabase/supabase-js';

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL;
const supabaseKey = import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY;

// Identifiant propre à chaque onglet
const TAB_ID_KEY = 'coala-docs-tab-id';

let tabId = window.sessionStorage.getItem(TAB_ID_KEY);

if (!tabId) {
  tabId = window.crypto.randomUUID();
  window.sessionStorage.setItem(TAB_ID_KEY, tabId);
}

export const supabase =
  supabaseUrl && supabaseKey
    ? createClient(supabaseUrl, supabaseKey, {
        auth: {
          storage: window.sessionStorage,
          storageKey: `coala-docs-auth-${tabId}`,
          persistSession: true,
          autoRefreshToken: true,
          detectSessionInUrl: true,
        },
      })
    : null;
