# Veidt

Veidt is a free webcomic aggregator. It allows you to read your
favorite free webcomics in a single place with a uniform interface.

Read online at <https://veidt.herokuapp.com/>.

Veidt downloads webcomics and checks for updates using [a small Python
script for each webcomic](veidt/comics), and stores the information in
a central database.

## Is it free?

At present, Veidt is free to use for everyone, and I pay the server
costs out of pocket. However, if it becomes popular, then Veidt could
start to take away from the advertising revenue that individual
creators derive from having people visit their websites directly, and
that would be unfair to them.

To address this concern, I require you to create a free user account
for Veidt, and keep usage analytics. If Veidt ever attracts a
significant number of users, then I plan to start charging a small
monthly subscription fee. Revenue from subscriptions will be used to
cover server hosting costs, and then the remainder will go directly to
the creators of the webcomics hosted on Veidt, in proportion to page
views or a similar metric. I do not plan to take any revenue as
profit.

No matter what happens, Veidt will remain open-source forever.

If you are a creator and you would prefer that your webcomic not be
viewable on Veidt, just shoot me an email at
[radon.neon@gmail.com](mailto:radon.neon@gmail.com) and I will replace
its entry with a redirect to your site.

## Can I help?

Absolutely. If you're not a programmer, you can help by [submitting an
issue](https://github.com/raxod502/straight.el/issues/new/choose),
such as:

* requesting a new webcomic to be added
* making a suggestion for an improvement or new feature
* reporting a problem

If you are a programmer and would like to add a new webcomic or fix a
problem, see the [contributing guide](CONTRIBUTING.md) for information
about how the code works.

## Why is it called Veidt?

<p align="center"><a
href="https://en.wikipedia.org/wiki/Watchmen"><img
src="doc/img/adrian-veidt.jpg" alt="Excerpt from the comic Watchmen,
showing Adrian Veidt watching world events unfold on a large array of
television screens" width="90%" /></a></p>

In Alan Moore's classic noir comic series
[Watchmen](https://en.wikipedia.org/wiki/Watchmen), Adrian Veidt is a
billionaire industrialist (of Veidt Enterprises fame) and retired
superhero (codenamed "Ozymandius") who is billed by media commentators
as the "smartest man alive". While devising his plans, Veidt often
predicts world events years ahead of time by watching dozens of
television news feeds in parallel, as shown in the comic panel above.

While Veidt the webapp is not guaranteed to turn you into a superhero,
it *will* at least let you keep tabs on all your favorite webcomic
feeds in one place.
