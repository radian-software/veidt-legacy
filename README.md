# Veidt

(Note: abandoned project. I decided against pursuing this model
because it felt insufficiently ethical.)

Veidt is an open-source webcomic aggregator. It allows you to read
your favorite free webcomics in a single place with a uniform
interface, and (if you want) receive email updates when new chapters
or pages are posted.

Read online at <https://veidt.enterprises>.

Veidt downloads webcomics and checks for updates using [a small Python
script for each webcomic](veidt/comics), and stores the information in
a central database.

## Is it free?

Veidt requires a small monthly subscription fee. All revenue, minus
hosting costs, is passed directly to the authors of the webcomics that
you read on Veidt. I do not take any profit; Veidt is provided as a
service to the community.

At first, I planned to make Veidt free, but then I realized that this
would be unfair to webcomic authors, who would otherwise be making
money from advertising and merchandise sold on their websites. I set
the subscription fee to make sure that authors would make more money,
not less, from their comics being read through Veidt.

Naturally, since Veidt is open-source, there is nothing stopping you
from running your own copy without paying. However, that would be
lame: authors deserve compensation for their work! If you want to read
for free, you can always just go to the upstream websites directly.

If you are an author and you would prefer that your webcomic not be
viewable on Veidt, just shoot me an email at
[radon.neon@gmail.com](mailto:radon.neon@gmail.com) and I will replace
its entry with a redirect to your site, no questions asked.

### Pricing

Veidt's pricing is based on making sure that webcomic authors are
fairly compensated for their work. [From
Wikipedia](https://en.wikipedia.org/wiki/Business_of_webcomics#Advertisement_and_product_placement),
a ballpark figure for advertising revenue is $1 to $2 per 1,000
pageviews. Veidt's pricing should therefore be something in this
range.

Once Veidt has a nontrivial number of users, I'll be able to calculate
the average number of pageviews per user per month. To get started,
however, I looked at my browsing history for the past 2 years and
found that I had read an average of 875 webcomic pages per month. If
we take me as a representative user, this would suggest a fair pricing
of about $1.30/month for Veidt.

To account for additional revenue sources, and to be extra sure that
authors are being fairly compensated, I've set the initial price at
$3/month.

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
