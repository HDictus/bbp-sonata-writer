"""Methods for writing sonata files."""
import h5py
import numpy as np
import json
import pandas as pd

# TODO: LEADS TO BUGS WHEN NODES NOT SORTED! FIX!!! (or wait, did I just have an old version installed?)
def write_nodes(nodes_dfs, filepath):
    with h5py.File(filepath, 'w') as upper:
        hfile = upper.create_group('nodes')
        for popname, df in nodes_dfs.items():
            df = df.sort_index()
            pop_group = hfile.create_group(popname)
            pop_group.create_dataset('node_id', data=df.index.values)
            zero = np.zeros(len(df))
            pop_group.create_dataset('node_type_id', data=zero)
            pop_group.create_dataset('node_group_id', data=zero)
            pop_group.create_dataset('node_group_index', data=zero)
            subgroup = pop_group.create_group('0')
            for col in df.columns:
                values = df[col].values
                if values.dtype == np.bool_:
                    values = values.astype('int8')
                elif str(values.dtype) == 'category':
                    values = values.astype(str) 
                    subgroup.create_dataset(col, data=list(values), dtype=h5py.h5t.string_dtype())
                    continue
                subgroup.create_dataset(col, data=values)

# TODO: clearer error message when you accidentally pass a df instead of a dict
def write_edges(edges_dfs, filepath):
    with h5py.File(filepath, 'w') as upper:
        hfile = upper.create_group('edges')
        for popname, df in edges_dfs.items():
            df = df.sort_values(['@target_node', '@source_node']).reset_index(drop=True)
            pop_group = hfile.create_group(popname)
            zero = np.zeros(len(df))
            pop_group.create_dataset('edge_type_id', data=zero)
            pop_group.create_dataset('edge_group_index', data=zero)
            pop_group.create_dataset('edge_group_id', data=zero)
            pop_group.create_dataset('edge_id', data=df.index.values)
            src = pop_group.create_dataset('source_node_id', data=df['@source_node'].values)
            tgt = pop_group.create_dataset('target_node_id', data=df['@target_node'].values)
            create_indices(pop_group, df[['@source_node', '@target_node']])
            sp, tp = popname.split("__")[:2]
            src.attrs['node_population'] = sp
            tgt.attrs['node_population'] = tp
            subgroup = pop_group.create_group('0')
            for col in df.columns:
                if col in ['@source_node', '@target_node']:
                    continue
                subgroup.create_dataset(col, data=df[col].values)


def create_indices(pop_group, ids_dataframe):
    indices = pop_group.create_group('indices')
    src_to_tgt = indices.create_group('source_to_target')
    _make_one_way_indices(src_to_tgt, ids_dataframe['@source_node'])
    tgt_to_src = indices.create_group('target_to_source')
    _make_one_way_indices(tgt_to_src, ids_dataframe['@target_node'])


def _make_one_way_indices(group, values):
    source_to_range, range_to_edge_id = index_column(values)
    group.create_dataset('node_id_to_ranges', data=source_to_range)
    group.create_dataset('range_to_edge_id', data=range_to_edge_id)


def index_column(column_values):
    ranges = _get_ranges(column_values)

    ranges_df = pd.DataFrame({
          'start': ranges[:, 0],
          'end': ranges[:, 1],
         'node_id': column_values.iloc[ranges[:, 0]]}
        ).sort_values('node_id')
    node_id_to_range = _get_ranges(ranges_df['node_id'])
    range_to_edge_id = ranges_df[['start', 'end']].values
    num_nodes = column_values.max() + 1
    if len(node_id_to_range) < num_nodes:
        node_ids = np.arange(num_nodes)
        missing = node_ids[~np.isin(node_ids, column_values)]
        nid_to_rng_list = list(node_id_to_range)
        for m in missing:
            nid_to_rng_list.insert(m, [-1, 0])
        node_id_to_range = np.array(nid_to_rng_list)
    return node_id_to_range, range_to_edge_id


def _get_ranges(column_values):
    starts = np.nonzero(
        (column_values != column_values.shift()).values
    )[0]
    return np.transpose([starts, list(starts[1:]) + [len(column_values)]]) 


def write_circuit(circuit_dict, circuit_dir, node_sets, **other_attrs):
    nodes_dir = circuit_dir / 'nodes'
    edges_dir = circuit_dir / 'edges'
    nodes_dir.mkdir()
    edges_dir.mkdir()
    node_sets_path = circuit_dir / 'node_sets.json'
    node_sets_path.write_text(json.dumps(node_sets, indent=4))
    config = {
        'version': 2,
        'manifest': {'$BASE_DIR': '.'},
        'node_sets_file': '$BASE_DIR/node_sets.json',
        'networks': {'nodes': [], 'edges': []}
    }

    for key, df in circuit_dict.items():
        if isinstance(key, tuple):
            edgetype = 'chemical_synapse'
            popname = f'{key[0]}__{key[1]}__{edgetype}'
            filename = f'{popname}.h5'
            write_edges({popname: df}, edges_dir / filename)
            config['networks']['edges'].append({
                'edges_file': f'$BASE_DIR/edges/{filename}',
                'populations': {popname: {'type': edgetype}}
            })
            continue
        popname = key
        write_nodes({popname: df}, nodes_dir / f'{popname}.h5')
        config['networks']['nodes'].append({
            'nodes_file': f'$BASE_DIR/nodes/{popname}.h5',
            'populations': {popname: {'type': 'point_neuron'}}
        })

    config.update(**other_attrs)
    (circuit_dir / 'circuit_config.json').write_text(json.dumps(config, indent=4))
