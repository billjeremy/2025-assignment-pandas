"""Plotting referendum results in pandas.

In short, we want to make beautiful map to report results of a referendum. In
some way, we would like to depict results with something similar to the maps
that you can find here:
https://github.com/x-datascience-datacamp/datacamp-assignment-pandas/blob/main/example_map.png

To do that, you will load the data as pandas.DataFrame, merge the info and
aggregate them by regions and finally plot them on a map using ⁠ geopandas ⁠.
"""
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt


def load_data():
    """Load data from the CSV files referundum/regions/departments."""
    referendum = pd.read_csv("data/referendum.csv", sep=";")
    regions = pd.read_csv("data/regions.csv")
    departments = pd.read_csv("data/departments.csv")

    return referendum, regions, departments


def merge_regions_and_departments(regions, departments):
    """Merge regions and departments in one DataFrame.

    The columns in the final DataFrame should be:
    ['code_reg', 'name_reg', 'code_dep', 'name_dep']
    """
    regions = regions.rename(columns={"code": "code_reg", "name": "name_reg"})
    departments = departments.rename(
        columns={
            "region_code": "code_reg",
            "code": "code_dep",
            "name": "name_dep",
        }
    )
    # Merge on code_reg
    merged = pd.merge(
        regions[["code_reg", "name_reg"]],
        departments[["code_dep", "name_dep", "code_reg"]],
        on="code_reg",
    )
    return merged[["code_reg", "name_reg", "code_dep", "name_dep"]]


def merge_referendum_and_areas(referendum, regions_and_departments):
    """Merge referendum and regions_and_departments in one DataFrame.

    You can drop the lines relative to DOM-TOM-COM departments, and the
    french living abroad, which all have a code that contains ⁠ Z ⁠.

    DOM-TOM-COM departments are departements that are remote from metropolitan
    France, like Guadaloupe, Reunion, or Tahiti.
    """
    referendum["Department code"] = referendum["Department code"].apply(
        lambda x: str(x).zfill(2)
    )
    merged = pd.merge(
        referendum,
        regions_and_departments,
        left_on="Department code",
        right_on="code_dep"
    )

    merged = merged[~merged["code_reg"].str.contains("Z", na=False)]

    return merged


def compute_referendum_result_by_regions(referendum_and_areas):
    """Return a table with the absolute count for each region.

    The return DataFrame should be indexed by ⁠ code_reg ⁠ and have columns:
    ['name_reg', 'Registered', 'Abstentions', 'Null', 'Choice A', 'Choice B']
    """
    aggregated = referendum_and_areas.groupby(["code_reg", "name_reg"])[
        ["Registered", "Abstentions", "Null", "Choice A", "Choice B"]
    ].sum().reset_index()
    # Set index to code_reg
    return aggregated.set_index("code_reg")


def plot_referendum_map(referendum_result_by_regions):
    """Plot a map with the results from the referendum.

    * Load the geographic data with geopandas from ⁠ regions.geojson ⁠.
    * Merge these info into ⁠ referendum_result_by_regions ⁠.
    * Use the method ⁠ GeoDataFrame.plot ⁠ to display the result map.
    The results
      should display the rate of 'Choice A' over all expressed ballots.
    * Return a gpd.GeoDataFrame with a column 'ratio' containing the results.
    """
    regions_gdf = gpd.read_file("data/regions.geojson")
    merged_gdf = regions_gdf.merge(
        referendum_result_by_regions,
        left_on="nom",  # 'nom' is common in French geojsons for regions
        right_on="name_reg"
    )
    # Calculate ratio: Choice A / (Choice A + Choice B)
    merged_gdf["ratio"] = merged_gdf["Choice A"] / (
        merged_gdf["Choice A"] + merged_gdf["Choice B"]
    )
    merged_gdf.plot(column="ratio", legend=True)
    return merged_gdf


if __name__ == "_main_":

    referendum, df_reg, df_dep = load_data()
    regions_and_departments = merge_regions_and_departments(
        df_reg, df_dep
    )
    referendum_and_areas = merge_referendum_and_areas(
        referendum, regions_and_departments
    )
    referendum_results = compute_referendum_result_by_regions(
        referendum_and_areas
    )
    print(referendum_results)

    plot_referendum_map(referendum_results)
    plt.show()
