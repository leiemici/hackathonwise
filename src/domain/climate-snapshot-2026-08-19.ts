// gerado por gerar_snapshot.py em 2026-08-19 — server-only, nao importar no cliente
export const CLIMATE_SNAPSHOT_2026_08_19 = {
  "id": "climate-snapshot-2026-08-19",
  "version": 1,
  "locality": {
    "name": "Jundiapeba, Mogi das Cruzes - SP",
    "lat": -23.54528,
    "lon": -46.26139,
    "spatialSupport": "centroide de distrito (aproximado)",
    "ibge": 3530607,
    "cptecId": 3306
  },
  "fetchedAt": "2026-08-19T15:00:00-03:00",
  "sources": [
    {
      "sourceId": "cptec-previsao-municipal",
      "official": true,
      "url": "https://servicos.cptec.inpe.br/XML/cidade/3306/previsao.xml",
      "observedAt": "2026-08-19",
      "validUntil": "2026-08-20T12:00:00",
      "horizon": "4d",
      "spatialSupport": "municipio",
      "kind": "forecast",
      "data": [
        {
          "dia": "2026-08-19",
          "tempo": "pn",
          "maxima": 29.0,
          "minima": 17.0
        },
        {
          "dia": "2026-08-20",
          "tempo": "pn",
          "maxima": 29.0,
          "minima": 16.0
        },
        {
          "dia": "2026-08-21",
          "tempo": "pn",
          "maxima": 23.0,
          "minima": 12.0
        },
        {
          "dia": "2026-08-22",
          "tempo": "pn",
          "maxima": 18.0,
          "minima": 10.0
        }
      ]
    },
    {
      "sourceId": "open-meteo-forecast",
      "official": false,
      "url": "https://api.open-meteo.com/v1/forecast",
      "observedAt": "2026-08-19T15:00:00-03:00",
      "validUntil": "2026-08-20T03:00:00",
      "horizon": "14d",
      "spatialSupport": "grade ~11 km",
      "kind": "forecast",
      "model": "ECMWF IFS / DWD ICON (best_match)",
      "data": {
        "daily": {
          "time": [
            "2026-08-12",
            "2026-08-13",
            "2026-08-14",
            "2026-08-15",
            "2026-08-16",
            "2026-08-17",
            "2026-08-18",
            "2026-08-19",
            "2026-08-20",
            "2026-08-21",
            "2026-08-22",
            "2026-08-23",
            "2026-08-24",
            "2026-08-25",
            "2026-08-26",
            "2026-08-27",
            "2026-08-28",
            "2026-08-29",
            "2026-08-30",
            "2026-08-31",
            "2026-09-01"
          ],
          "temperature_2m_max": [
            23.5,
            28.8,
            25.2,
            22.0,
            26.1,
            27.8,
            29.6,
            29.8,
            28.7,
            25.9,
            21.9,
            21.4,
            18.1,
            26.2,
            29.6,
            31.1,
            34.3,
            34.7,
            35.6,
            36.2,
            26.6
          ],
          "temperature_2m_min": [
            14.0,
            15.1,
            16.2,
            15.8,
            14.6,
            15.0,
            14.3,
            14.4,
            15.7,
            12.5,
            10.4,
            11.9,
            13.2,
            13.6,
            14.8,
            16.7,
            19.4,
            20.4,
            19.2,
            20.6,
            14.8
          ],
          "precipitation_sum": [
            0.0,
            0.0,
            0.7,
            3.6,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            2.7,
            0.0,
            0.0,
            0.6,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            7.2
          ],
          "et0_fao_evapotranspiration": [
            2.67,
            3.27,
            2.4,
            1.94,
            3.23,
            3.45,
            3.76,
            4.0,
            3.98,
            3.31,
            3.24,
            3.2,
            1.71,
            2.96,
            3.71,
            4.91,
            6.08,
            4.95,
            5.15,
            7.09,
            4.41
          ],
          "precipitation_probability_max": [
            2,
            35,
            41,
            98,
            4,
            0,
            0,
            0,
            0,
            53,
            2,
            2,
            22,
            33,
            36,
            25,
            4,
            3,
            14,
            26,
            29
          ]
        }
      }
    },
    {
      "sourceId": "nasa-power-climatology",
      "official": true,
      "url": "https://power.larc.nasa.gov/api/temporal/climatology/point",
      "observedAt": "climatologia multianual",
      "validUntil": null,
      "horizon": "climatologia",
      "spatialSupport": "grade 0.5 deg",
      "kind": "historical_context",
      "note": "contexto historico — NAO e previsao. Unica base licita para o periodo de colheita (out-nov).",
      "data": {
        "AUG": {
          "PRECTOTCORR": 1.18,
          "RH2M": 75.38,
          "T2M": 17.71,
          "T2M_MAX": 33.24,
          "T2M_MIN": 4.08
        },
        "SEP": {
          "PRECTOTCORR": 2.25,
          "RH2M": 74.27,
          "T2M": 19.49,
          "T2M_MAX": 38.16,
          "T2M_MIN": 4.01
        },
        "OCT": {
          "PRECTOTCORR": 3.42,
          "RH2M": 76.53,
          "T2M": 20.93,
          "T2M_MAX": 38.85,
          "T2M_MIN": 8.74
        },
        "NOV": {
          "PRECTOTCORR": 5.03,
          "RH2M": 79.78,
          "T2M": 21.15,
          "T2M_MAX": 35.85,
          "T2M_MIN": 10.42
        },
        "DEC": {
          "PRECTOTCORR": 5.94,
          "RH2M": 81.36,
          "T2M": 22.39,
          "T2M_MAX": 33.92,
          "T2M_MIN": 12.01
        }
      }
    }
  ]
} as const;
