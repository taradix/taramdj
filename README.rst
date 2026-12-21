TaraMDJ
=======

.. image:: https://github.com/taradix/taramdj/actions/workflows/test.yml/badge.svg
   :target: https://github.com/taradix/taramdj/actions/workflows/test.yml
   :alt: Test

Maison des Jeunes calendar.

How it works
------------

1. Events are entered in a Google spreadsheet shared read-only.
2. The nginx of the ``frontend`` container serves that spreadsheet as CSV at
   ``/evenements.csv`` and caches the response for 5 minutes.
3. The browser reads the CSV and draws the month grid.

The spreadsheet ID never leaves the server, there's no CORS and no API key,
and Google gets one request every 5 minutes instead of one per visit.

The spreadsheet
---------------

One tab (``SHEET_TAB``, ``Evenements`` by default) with a header row:

.. list-table::
   :header-rows: 1
   :widths: 15 15 70

   * - Column
     - Required
     - Content
   * - ``Début``
     - yes
     - ``YYYY-MM-DD`` or ``YYYY-MM-DD HH:MM``
   * - ``Fin``
     - no
     - same format; empty = single-day event
   * - ``Titre``
     - yes
     - name shown in the day's cell
   * - ``Lieu``
     - no
     - shown in the details panel
   * - ``Lien``
     - no
     - "Plus de détails" URL
   * - ``Description``
     - no
     - free text; commas are allowed

Rows without a valid ``Début`` or without a ``Titre`` are skipped, so drafts
can stay in the spreadsheet.

**Important**: format the ``Début`` and ``Fin`` columns as *Plain text*
(Format > Number > Plain text), otherwise Sheets rewrites the dates.

Times are shown as entered, without time zone conversion: ``19:00`` in the
spreadsheet shows ``19:00``.

To share the spreadsheet: Share > General access > "Anyone with the link" >
*Viewer*. Copy the ID from the URL:

.. code-block::

   https://docs.google.com/spreadsheets/d/<SHEET_ID>/edit

Setup
-----

Copy ``.env.example`` to ``.env`` and fill in the values:

.. code-block:: text

    cp .env.example .env

Issue the first certificate, as described in `taracert
<https://github.com/taradix/taracert#first-certificate>`_.

Deploy:

.. code-block:: text

    make deploy

Configuration
-------------

.. list-table::
   :header-rows: 1
   :widths: 25 10 15 50

   * - Variable
     - Required
     - Default
     - Purpose
   * - ``SERVER_HOSTNAME``
     - yes
     - —
     - Public hostname, also the certificate CN
   * - ``SHEET_ID``
     - yes
     - —
     - Google spreadsheet ID
   * - ``SHEET_TAB``
     - no
     - ``Evenements``
     - Name of the tab with the events
   * - ``RELOAD_SERVICES``
     - no
     - —
     - Services to reload after a certificate renewal
   * - ``IPV4_NETWORK``
     - no
     - ``172.22.1``
     - Docker subnet; must not conflict with other projects
   * - ``NGINX_TRUSTED_PROXIES``
     - no
     - —
     - Proxies that send the PROXY protocol header to port 8443

Development
-----------

.. code-block:: sh

   cd frontend
   npm install
   SHEET_ID=... npm run dev

In development, Vite proxies ``/evenements.csv`` to Google itself; nginx isn't
in the path.


Contributing
------------

See `how to contribute <https://github.com/taradix/.github/blob/main/docs/CONTRIBUTING.md>`_.
