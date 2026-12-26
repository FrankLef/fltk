import polars as pl

from .vars import RawVars, SumprodVars


def calculate(
    data: pl.DataFrame,
    sumprod: pl.DataFrame,
    raw_vars: RawVars,
    sump_vars: SumprodVars,
    missing_to_zero: bool = False,
) -> pl.DataFrame:
    _idx_from = sump_vars.idx_from
    _idx_to = sump_vars.idx_to
    _coef = sump_vars.sump_coef

    _idx = raw_vars.idx
    _groups = raw_vars.groups
    _value = raw_vars.value
    _newvalue = raw_vars.newvalue

    dfs = []
    for _, sump_df in sumprod.group_by(_idx_to):
        for _, raw_df in data.group_by(_groups):
            merged_df = sump_df.join(
                raw_df, left_on=_idx_from, right_on=_idx, how="left"
            )
            if missing_to_zero:
                prod_group = pl.col(_coef).fill_null(0) * pl.col(_value).fill_null(
                    0
                ).alias(_newvalue)
            else:
                prod_group = (pl.col(_coef) * pl.col(_value)).alias(_newvalue)

            # if missing_to_zero:
            #     merged_df = merged_df.with_columns(
            #         (pl.col(_coef).fill_null(0) * pl.col(_value).fill_null(0)).alias(
            #             _newvalue
            #         )
            #     )
            # else:
            #     merged_df = merged_df.with_columns(
            #         (pl.col(_coef) * pl.col(_value)).alias(_newvalue)
            #     )
            merged_df = merged_df.with_columns(prod_group)
            dfs.append(merged_df)

    all_df = pl.concat(dfs, how="vertical")

    all_groups = list(_groups) + [_idx_to]
    if missing_to_zero:
        final_df = (
            all_df.group_by(all_groups)
            .agg(pl.col(_newvalue).sum().alias(_newvalue))
            .sort(all_groups)
        )
    else:
        final_df = (
            all_df.group_by(all_groups)
            .agg(
                pl.when(pl.col(_newvalue).is_null().any())
                .then(pl.lit(None))
                .otherwise(pl.col(_newvalue).sum())
                .alias(_newvalue)
            )
            .sort(all_groups)
        )

    final_df = final_df.rename({_idx_to: _idx})

    return final_df
