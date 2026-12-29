/* Runs last: loads the tables, then opens the page in the address. */
'use strict';
boot().then(()=>{addEventListener('hashchange',route);return route()}).catch(e=>{$('#content').innerHTML=`<section class="band"><h1>Critical Raw Materials Platform</h1><p>The data tables could not be loaded: ${esc(e.message)}. If you opened the file from a folder, start a small web server first. The README says how.</p></section>`});
