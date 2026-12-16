# Where is social housing under the most pressure in England?

I built a Power BI dashboard that compares social housing and homelessness in all 296 council areas in England. It brings together 29 official spreadsheets, cleaned and checked in Python.

**[See the dashboard](#see-the-dashboard)** · **[Full report (PDF)](docs/SocialHousingPressure.pdf)** · **[Open it yourself](#open-it-yourself)**

<p><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/images/readme/hero-phone-dark.png">
  <source media="(max-width: 600px)" srcset="docs/images/readme/hero-phone-light.png">
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme/hero-desktop-dark.png">
  <img src="docs/images/readme/hero-desktop-light.png" width="100%" alt="London has over half of England's households in temporary accommodation. It has 15% of all households, but 56% of those in temporary accommodation, at the end of March 2026. In total, 135,580 households and 177,530 children across 296 council areas.">
</picture></p>

## See the dashboard

Colour the map five ways, filter by region or year, or click a council to see its figures. Every council has its own profile page.

![Walkthrough of the dashboard: choosing Newham on the map, changing what the map shows, then moving through the other pages](docs/images/walkthrough.gif)

<details>
<summary>See every page</summary>

**Overview**

![Overview page: headline figures, a map with one hexagon for each council, and charts comparing London with other regions](docs/images/01-overview.png)

**Homelessness**

![Homelessness page: temporary accommodation in London and the rest of England over time, households owed help each year, and a table of councils](docs/images/02-homelessness.png)

**Pressure**

![Pressure page: temporary accommodation plotted against new lettings for each council, with a table of councils ranked by pressure score](docs/images/03-pressure.png)

**Supply and rents**

![Supply and rents page: new lettings by year, social homes and re-lets by region, and social rents compared with market rents](docs/images/04-supply-and-rents.png)

**Council profile**

![Council profile page, showing Newham](docs/images/05-council-profile.png)

**Notes**

![Notes page: sources, limits, how the pressure score works and what the terms mean](docs/images/06-notes.png)

</details>

## What I found

<p><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/images/readme/growth-phone-dark.png">
  <source media="(max-width: 600px)" srcset="docs/images/readme/growth-phone-light.png">
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme/growth-desktop-dark.png">
  <img src="docs/images/readme/growth-desktop-light.png" width="100%" alt="Left: households in temporary accommodation from September 2019 to March 2026. London rose from 58,230 to 76,020, and the rest of England from 29,160 to 59,560. Right: change since September 2019. London up 31%, rest of England up 104%, England up 55%.">
</picture></p>

- **Temporary accommodation is up 55% since September 2019.** At the end of March 2026, 135,580 households were in it, with 177,530 children. Both were record highs at the time.
- **It's growing fastest outside London.** The number has more than doubled in the rest of England, against a 31% rise in London.
- **London still has by far the highest rate.** It has 21 households in temporary accommodation for every 1,000, against 3 in the rest of England. In Newham it's 60.

## More social homes doesn't mean more lettings

<p><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/images/readme/supply-phone-dark.png">
  <source media="(max-width: 600px)" srcset="docs/images/readme/supply-phone-light.png">
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme/supply-desktop-dark.png">
  <img src="docs/images/readme/supply-desktop-light.png" width="100%" alt="Left: social homes per 1,000 households and the share re-let in 2024/25, by region. London 228 and 2.7%, North East 221 and 6.6%, West Midlands 186 and 5.4%, North West 181 and 5.8%, Yorkshire and The Humber 176 and 6.0%, East of England 157 and 5.2%, East Midlands 152 and 5.6%, South East 137 and 4.8%, South West 135 and 5.3%. Right: new social lettings in England fell from 386,000 in 2013/14 to 253,000 in 2024/25.">
</picture></p>

- **Few homes come free in London.** It has more social homes per household than any other region, but under 3% were re-let in 2024/25. That's about half the rate elsewhere.
- **New lettings fell by a third, then levelled off.** They dropped from a peak in 2013/14 and have been fairly steady since 2021/22.
- **The gap to private rents is widest in London.** Social rents there are about a third of market rents, against two thirds in the North East. The government suggests [this gap](https://www.gov.uk/government/statistics/social-housing-lettings-in-england-april-2024-to-march-2025) is one reason fewer homes are being let.

## Which councils are under the most pressure

I ranked councils on three rates per 1,000 households: households in temporary accommodation, households owed help with homelessness, and new social lettings. The score is the average of the three rankings. Fewer lettings counts as more pressure.

<p><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/images/readme/pressure-phone-dark.png">
  <source media="(max-width: 600px)" srcset="docs/images/readme/pressure-phone-light.png">
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme/pressure-desktop-dark.png">
  <img src="docs/images/readme/pressure-desktop-light.png" width="100%" alt="Left: the 11 highest pressure scores for 2024/25. Newham 97, Westminster 95, Luton 95, Barnet 94, Redbridge 91, Enfield 90, Wandsworth 89, then Havering, Greenwich, Waltham Forest and Ealing on 88. All are in London except Luton. Right: Newham scores 97 and Luton 95, but in March 2025 Newham had 56 households in temporary accommodation per 1,000 and Luton had 14. The score covers 272 councils, and 24 are left out, including Lambeth and Southwark.">
</picture></p>

> [!IMPORTANT]
> This is my own score, not an official one. It shows where a council ranks, not how big the gap is. It also leaves out 24 councils with incomplete returns, 10 of them in London. [More on how far to trust it](#how-far-to-trust-it).

## Why I built it

Homelessness, lettings and housing stock are published separately, in spreadsheets that don't line up. I wanted one place where you could look up any council and see all three together.

## How it works

1. **Collect.** Python downloads the spreadsheets from GOV.UK, including 27 quarters of homelessness data.
2. **Read.** The layout of the homelessness tables changed several times. The code finds most columns by checking that the figures add up, instead of relying on fixed positions.
3. **Match the councils.** Dozens of councils merged or changed code between 2009 and 2024. Everything is converted to the 296 councils that exist now.
4. **Check.** 29 automated checks run at the end of every build. About half compare the results with published totals, and the rest look for problems such as missing or duplicated councils.
5. **Show.** The dashboard uses a star schema (shared council, region and date tables) and 154 DAX measures. Some of them draw the small pictures, including the hexagon map, so they change with the filters.

**Where to find things**

- **Reading the homelessness tables:** [`homelessness.py`](src/homelessness.py)
- **Matching old councils to new ones:** [`geography.py`](src/geography.py)
- **The 29 checks:** [`validate.py`](src/validate.py)
- **The DAX measures:** [`_Measures.tmdl`](powerbi/SocialHousingPressure.SemanticModel/definition/tables/_Measures.tmdl)
- **Every table and column, with a diagram:** [data dictionary](docs/data_dictionary.md)

**Built with** Power BI (DAX, Power Query) and Python (pandas).

## How far to trust it

- **Some councils don't send their figures.** Between 7 and 29 were missing from the temporary accommodation data each quarter. England and regional totals use the published figures, which include estimates for them.
- **A missing council could change the ranking.** Lambeth and Southwark have some of the highest rates of temporary accommodation, but neither has a score.
- **New lettings are slightly undercounted.** The council figures add up to about 253,000 for 2024/25. The government's estimate, which allows for missing returns, is 263,000. The earliest year, 2009/10, is less complete than the rest.
- **The dashboard puts social rents at half of market rents, but the official figure is 41%.** Mine gives more weight to areas with more re-lets, and expensive London has few. The [government's figure](https://www.gov.uk/government/statistics/social-housing-lettings-in-england-april-2024-to-march-2025) compares with the average market rent across England.
- **Housing association growth isn't all new homes.** Their stock grew 13.7% from 2015 to 2025, but that includes shared ownership and homes transferred from councils. Council-owned homes aren't in that trend.
- **Some rates mix dates.** Lettings, social homes and council homelessness duties are all divided by the latest household numbers, not the numbers at the time.

## What's next

- Add [April to June 2026](https://www.gov.uk/government/statistics/statutory-homelessness-in-england-april-to-june-2026), published in November, when the number of households in temporary accommodation rose again to 136,280.
- Find a fair way to score the councils with missing returns.
- Publish the dashboard online, so people can use it without Power BI.

## Open it yourself

You'll need Power BI Desktop, which is free but only runs on Windows. You don't need Python unless you want to rebuild the data.

<details>
<summary>Open the dashboard</summary>

1. Download or clone this repository.
2. Open `powerbi/SocialHousingPressure.pbip` in Power BI Desktop.

It loads its data from this repository on GitHub. To use your own copy instead, go to **Transform data > Edit parameters**, set `DataFolder` to the full path of your `data\processed\` folder, ending in a backslash, then refresh.

</details>

<details>
<summary>Rebuild the data</summary>

You'll need Python 3.10 or later.

```bash
pip install -r requirements.txt
python src/build_model.py      # downloads the sources, builds the data and runs the checks
python src/validate.py         # runs the checks again on their own
```

The first run takes several minutes, because the homelessness files are large. After that it takes about a minute.

To add a new quarter, add its link to `HOMELESSNESS` in [`config.py`](src/config.py) and run it again. Two checks in [`validate.py`](src/validate.py) compare with the figures published for March 2026, so add the same for the new quarter.

To redraw the images on this page, run `pip install pillow`, then `python docs/build_readme_figures.py`. It needs Edge or Chrome.

</details>

<details>
<summary>What's in each folder</summary>

- [`powerbi`](powerbi): the dashboard, saved as text files so changes can be tracked
- [`src`](src): the Python code
- [`data/processed`](data/processed): the cleaned tables the dashboard uses
- [`data/lookups`](data/lookups): where each council sits on the dashboard's map
- [`docs`](docs): the PDF, data dictionary and images

</details>

## Data sources

All published on GOV.UK under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

- **Homelessness:** Ministry of Housing, Communities and Local Government, [detailed local authority tables](https://www.gov.uk/government/statistical-data-sets/live-tables-on-homelessness), to March 2026
- **Lettings, re-lets and rents:** the same ministry, [social housing lettings in England](https://www.gov.uk/government/statistics/social-housing-lettings-in-england-april-2024-to-march-2025), to March 2025
- **Housing association homes:** Regulator of Social Housing, [stock and rents in England](https://www.gov.uk/government/statistics/private-registered-provider-social-housing-stock-and-rents-in-england-2024-to-2025), 2015 to 2025
