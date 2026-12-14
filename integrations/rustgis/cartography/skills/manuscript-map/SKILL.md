---
name: manuscript-map
description: Use when a map author asks the RustGIS AI Assistant to create or revise editable layers, a named map and a journal layout from their data, including the synthetic catchment nitrate exercise.
---

# Make a manuscript map in RustGIS

Work in the open RustGIS project. Use the host tools available to the current assistant and the built-in `explore-data`, `thematic-map` and `print-layout` skills as needed. Look up command IDs and parameter schemas in the installed version. Keep the interview, tool results, design decisions and list of created objects in this conversation. The same workflow applies to a tool-capable local Ollama model or another configured provider.

## Establish the brief and capture the data

1. Read the request for the question, intended reader, study area, dates, data source, target width and desired output. Ask only for missing information that affects the next scientific or design decision. For the catchment exercise, ask where the largest share of valid samples met the study threshold and where sampling is too sparse for comparison. Confirm the sampled substance, threshold, units, denominator and study period from the supplied brief or metadata.
2. Inventory the project, active map, its layers and layouts **before creating a map**. Identify the chosen layer by its returned identifier or unambiguous name, geometry type, feature count, CRS, attributes and extent. Record the original map and active selection. Use the declared rows or layer extent for the requested analysis, and clarify if only the selection should be mapped.
3. For a new output map, identify how to transfer the actual features first. Use a host-supported layer copy or a verified feature collection with its original geometry, attributes, stable feature IDs and CRS. Alternatively re-open the same local source in the target map using the host's supported file workflow. A layer mention or table summary is sufficient to identify a source, but cannot supply its polygon coordinates. If the source is inaccessible after a map switch, return to the original map and recover it or ask for the actual file. Keep the original map and layers available.

## Check the synthetic catchment exercise

When the chosen input is the pilot `catchments.geojson`, inspect its four polygons. Check that `catchment_id` is unique, `name` is populated, and `n_valid` and `n_high` are whole counts with `0 <= n_high <= n_valid`. Check `share_pct` against `100 * n_high / n_valid` only for rows meeting the study's five-valid-sample minimum. For the supplied fixture, check these source values and exact `map_class` strings before styling.

| Valid samples | At or above the threshold | Published share | Legend class |
| --- | --- | --- | --- |
| 10 | 3 | 30% | `25 to <50%` |
| 8 | 0 | 0% | `0 to <25%` |
| 3 | 1 | null | `1–4 valid samples` |
| 0 | 0 | null | `No valid samples` |

For a discrepancy, show the actual feature ID, values and failed check. Resolve the source or interpretation before publishing that result. These four cases are a teaching fixture. Use the actual classifications, units, sources and eligibility rules for any other dataset.

## Build editable project objects

1. Check for an existing output under the proposed names. Reuse an object only when its identity, source and role match this task. Otherwise use a new, unambiguous name. Create a named **map in the current project**, for example `Catchment nitrate`, using `map.new`. Inspect the new active map and capture its identifier or unique name. When using the captured GeoJSON, use `layer.addDataText` with the original data text and a GeoJSON filename according to the installed schema. Compare the added layer's feature IDs, attributes, counts and extent with the source. Record the host's returned IDs. Resolve any missing identifier through the project inventory before further edits.
2. Style the native polygon layer by `map_class` for the pilot. Give the two numeric classes ordered light-to-dark fills, sparse sampling its own pattern or distinct keyed symbol, and no valid samples a separate symbol. Put the measured-zero class on the numeric scale. Label priority features from `name`; where supplied, add sampling locations as a separate editable point layer, and key any annotation to the correct feature. Match legend text to the rendered symbols and check each of the four cases by ID. If a symbol is unavailable, record the substitution and verify that readers can still distinguish its meaning.
3. Create a named native layout, for example `Catchment nitrate figure`. For the pilot call `layout.new` with `width` 89, `height` 130 and `orientation` set explicitly to `portrait`. Read back the page dimensions in millimetres and verify the physical width is **89 mm** before placing elements. RustGIS 0.10.0 can swap the custom dimensions when using its default landscape orientation. If the width is wrong, correct the existing page and check again. Inspect the returned `elements` and reuse suitable defaults. On RustGIS 0.10.0 use the element IDs returned by the host when calling `layout.update`. Bind the main map frame to the new map. Use `layout.addFrame` for a labeled locator at a wider extent, save the returned frame ID, and identify the study area with an extent indicator or verified local context. For this fictional basin, identify the geography as synthetic. Fit an explicit title with place and period, a legend with units and special classes, an evidence-based annotation, a scale bar calibrated to the main frame, orientation and a credit strip. Reflow elements at final width. No external basemap is needed for the pilot.
4. Carry forward verified author, source, license/attribution, citation, data dates and version, projection/CRS, units, threshold and sampling rule, uncertainty and map revision timestamp with time zone. Put the compact credits on the figure. Retain full sources, transformations, class definitions and limitations in the map/project metadata or an accompanying provenance record. Use an explicit unknown or a draft placeholder if an author, date or citation is missing. Report metadata fields the installed build cannot persist so the author can complete the record.

## Verify, revise and recover

Inspect the project again. Identify the named map, its editable layers, the layout, both frame targets and the IDs or unambiguous names of its elements. Check the detached proof at 89 mm for clipping, legibility and the difference between zero and no samples. Use `view_map` when the provider supports image inputs. With a text-only model, check the object state and invite the author to inspect the visible layout for the remaining visual checks. Ask the reader to identify the 30% catchment, the measured zero and the two sampling limitations before explaining the legend.

Apply follow-up requests to the affected objects. For a legend edit, address its recorded element and preserve the layer values, map and other layout items. If the threshold changes, obtain the underlying observations or recalculated counts, then rebuild all dependent classes and labels. Honor the host's undo history. Confirm what the latest undo step changed before reverting it, especially after a manual edit. On retry or interruption, inspect existing objects, finish only the missing steps and identify anything that failed. Report which objects are present, which checks passed and what remains unresolved. Claim a saved project or an exported SVG/PDF only after the host confirms the operation, and give the actual destination or download name.
