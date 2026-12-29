/* Settings for a public copy of the site. Leave a value empty and the site says plainly that the feature is not open yet. */
'use strict';
const CONFIG={
  repo:'https://github.com/ecofchima/critical-raw-materials-platform',   // address of the public repository
  api:'',                        // folder of the log in, 'api/' on a server with PHP and MySQL. See docs/HOSTING.md
  comparison:false,              // false hides every figure that comes from UN Comtrade; the links and the steps to repeat it stay
  newsletter:'',                 // address of a sign-up page run by a mailing service
  giscus:{repo:'',repoId:'',category:'',categoryId:''}   // from https://giscus.app: comments and likes through GitHub Discussions
};
