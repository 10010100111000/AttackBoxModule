/* =================================
------------------------------------
	Game Warrior Template
	Version: 1.0
 ------------------------------------ 
 ====================================*/


'use strict';


$(window).on('load', function() {
	/*------------------
		Preloder
	--------------------*/
	$(".loader").fadeOut(); 
	$("#preloder").delay(400).fadeOut("slow");

});

(function($) {

	/*------------------
		Navigation
	--------------------*/
	$('.nav-switch').on('click', function(event) {
		$('.main-menu').slideToggle(400);
		event.preventDefault();
	});


	/*------------------
		Background Set
	--------------------*/
	$('.set-bg').each(function() {
		var bg = $(this).data('setbg');
		$(this).css('background-image', 'url(' + bg + ')');
	});


	/*------------------
		Hero Slider
	--------------------*/
	$('.hero-slider').owlCarousel({
		loop: true,
		nav: false,
		dots: true,
		mouseDrag: false,
		animateOut: 'fadeOut',
    	animateIn: 'fadeIn',
		items: 1,
		autoplay: true
	});
	var dot = $('.hero-slider .owl-dot');
	dot.each(function() {
		var index = $(this).index() + 1;
		if(index < 10){
			$(this).html('0').append(index);
			$(this).append('<span>.</span>');
		}else{
			$(this).html(index);
			$(this).append('<span>.</span>');
		}
	});


	/*------------------
		News Ticker
	--------------------*/
	$('.news-ticker').marquee({
	    duration: 10000,
	    //gap in pixels between the tickers
	    //gap: 200,
	    delayBeforeStart: 0,
	    direction: 'left',
	    duplicated: true
	});

})(jQuery);



// The public Game Warrior pages are upstream static HTML, but member state
// and the category search are wired to real working behavior in this Lab.
(function () {
  fetch('/member/state', { credentials: 'same-origin' })
    .then(response => response.ok ? response.json() : Promise.reject())
    .then(data => {
      const panel = document.querySelector('.user-panel');
      if (!panel || !data.signed_in) return;
      panel.textContent = '';
      const account = document.createElement('a');
      account.href = '/account';
      account.textContent = 'Account: ' + data.username;
      const logout = document.createElement('a');
      logout.href = '/logout';
      logout.textContent = 'Sign out';
      panel.append(account, document.createTextNode(' / '), logout);
    }).catch(() => {});

  // Stock static template placeholders must not navigate to the top.
  document.querySelectorAll('a[href="#"]').forEach(link => {
    if (link.hasAttribute('data-toggle') || link.hasAttribute('data-target')) return;
    link.setAttribute('aria-disabled', 'true');
    link.setAttribute('tabindex', '-1');
    link.addEventListener('click', event => event.preventDefault());
  });

  const communityFilter = document.querySelector('.community-filter');
  if (communityFilter) {
    const select = communityFilter.querySelector('select');
    const posts = Array.from(document.querySelectorAll('.community-post-list > li'));
    const status = document.createElement('span');
    status.className = 'community-filter-status';
    status.setAttribute('role', 'status');
    status.setAttribute('aria-live', 'polite');
    communityFilter.appendChild(status);

    const applyCommunityFilter = function () {
      const mode = select.value;
      let visible = 0;
      posts.forEach(function (post) {
        const hasAttachment = Boolean(post.querySelector('.attachment-file'));
        const matches = mode === 'all' ||
          (mode === 'attachments' && hasAttachment) ||
          (mode === 'text' && !hasAttachment);
        post.hidden = !matches;
        if (matches) visible++;
      });
      status.textContent = visible + (visible === 1 ? ' update shown' : ' updates shown');
    };

    select.addEventListener('change', applyCommunityFilter);
    applyCommunityFilter();
  }

  const form = document.querySelector('.search-widget');
  if (!form) return;
  const input = form.querySelector('input');
  const cards = Array.from(document.querySelectorAll('.recent-game-item'));
  if (!input || !cards.length) return;
  const status = document.createElement('p');
  status.setAttribute('role', 'status');
  status.style.marginTop = '14px';
  form.after(status);
  form.addEventListener('submit', event => {
    event.preventDefault();
    const term = input.value.trim().toLowerCase();
    let visible = 0;
    cards.forEach(card => {
      const matches = !term || card.textContent.toLowerCase().includes(term);
      const wrapper = card.closest('.col-md-6') || card;
      wrapper.hidden = !matches;
      if (matches) visible++;
    });
    status.textContent = term ? visible + ' matching game posts' : '';
  });
  // Sidebar searches from the article page arrive with the same live filter.
  const initial = new URLSearchParams(window.location.search).get('q');
  if (initial) {
    input.value = initial;
    form.dispatchEvent(new Event('submit', {cancelable: true, bubbles: true}));
  }
})();
