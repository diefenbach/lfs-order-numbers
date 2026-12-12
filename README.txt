What is it?
===========

lfs_order_numbers is the default order number generator of LFS.

2.0.1 (unreleased)
==================

* Hand out every order number only once: get_next() reads and increments the
  stored number under a row lock, so concurrent checkouts no longer get the
  same number (needs a database with row locks, such as PostgreSQL)

1.2 (2017-02-23)
================

* Cleanups

1.1 (2015-04-21)
================

* Adds Django 1.8 support

1.0 (2013-03-22)
================

* Initial release
