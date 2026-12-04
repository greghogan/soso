const sosoSearch = {
  normalize: value => value.toLowerCase().replace(/&/g, ' and ').replace(/[-–]/g, ' '),
  remember(hash, replace = false) {
    if (hash === location.hash && !location.search) return;
    try {
      history[replace ? 'replaceState' : 'pushState'](history.state, '', location.href.split(/[?#]/, 1)[0] + hash);
    } catch {
      location.hash = hash;
    }
  }
};
