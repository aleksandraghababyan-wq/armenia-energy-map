# Հայաստանի էներգահամակարգը · Энергосистема Армении

Հայաստանի էներգետիկ ենթակառուցվածքների ինտերակտիվ քարտեզ՝ էլեկտրակայաններ, էլեկտրահաղորդման գծեր (35–500 կՎ), ենթակայաններ, գազատարներ և ՀԷԿ-երի կասկադներ՝ ռելիեֆի ֆոնի վրա։ Ինտերֆեյսը հայերեն է և ռուսերեն։

Интерактивная карта энергетической инфраструктуры Армении: электростанции, ЛЭП 35–500 кВ, подстанции, газопроводы и каскады ГЭС на фоне рельефа. Интерфейс на армянском и русском.

## Ինչպես բացել · Как открыть

Это статическая страница без сборки. Запустите любой локальный сервер в корне репозитория:

```sh
python3 -m http.server 8000
# затем откройте http://localhost:8000
```

Если открыть `index.html` напрямую как файл, браузер не загрузит `data.json`. Нужен сервер, например GitHub Pages.

## Файлы

| Файл | Что это |
|---|---|
| `index.html` | Страница карты (D3 v7 с cdnjs) |
| `data.json` | Станции, ЛЭП, подстанции, газопроводы, границы, реки, озёра |
| `terrain-light.jpg`, `terrain-dark.jpg` | Отмывка рельефа для светлой и тёмной темы (проекция Web Mercator) |
| `scripts/` | Скрипты пересборки данных |

## Пересборка данных

Нужен Python 3. Для `terrain.py` также нужны `numpy` и `Pillow`.

1. Выгрузите данные OSM через Overpass API в папку `raw/`:
   - `scripts/overpass-energy.txt` → `raw/osm.json`
   - `scripts/overpass-geography.txt` → `raw/osm2.json`
   - `scripts/overpass-boundaries.txt` → `raw/osm3.json`

   ```sh
   curl -sS -A "energy-map-builder/1.0" --data-urlencode data@scripts/overpass-energy.txt \
     https://overpass-api.de/api/interpreter -o raw/osm.json
   ```
2. Скачайте в `raw/` слои Natural Earth 10m: `ne_10m_admin_0_countries`, `ne_10m_admin_1_states_provinces`, `ne_10m_lakes`, `ne_10m_rivers_lake_centerlines` (GeoJSON из репозитория nvkelso/natural-earth-vector).
3. Запустите скрипты:

   ```sh
   python3 scripts/terrain.py   # рельеф: скачивает тайлы высот и пишет terrain-*.jpg
   python3 scripts/build.py     # станции, ЛЭП, подстанции, газопроводы
   python3 scripts/geo.py       # страны, области, озёра, реки (Natural Earth)
   python3 scripts/merge2.py    # всё вместе, армянские и русские названия → data.json
   ```

## Источники и лицензии

- Объекты энергетики, границы, реки и водохранилища: © участники [OpenStreetMap](https://www.openstreetmap.org/copyright), лицензия ODbL.
- Рельеф: Mapzen Terrain Tiles (AWS Open Data).
- Контуры соседних стран: Natural Earth (общественное достояние).
- Описания крупных станций составлены по открытым источникам. Точки со знаком ≈ (Севанская и Арзнинская ГЭС) нанесены приблизительно.

У многих малых ГЭС и СЭС мощность в OSM не указана, поэтому суммы мощностей на карте занижены.
