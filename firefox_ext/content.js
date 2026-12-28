// market slug = btc-updown-5m-<start unix ts>, start is a multiple of 300
const re = /^\/event\/btc-updown-5m-(\d+)/;
setInterval(() => {
  const m = location.pathname.match(re);
  const now = Math.floor(Date.now() / 1000 / 300) * 300;
  if (m && +m[1] !== now) location.replace(`/event/btc-updown-5m-${now}`);
}, 1000);
