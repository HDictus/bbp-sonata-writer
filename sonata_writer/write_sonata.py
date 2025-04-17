"""Methods for writing sonata files."""
import h5py
import numpy as np
import json


def write_nodes(nodes_dfs, filepath):
    with h5py.File(filepath, 'w') as upper:
        hfile = upper.create_group('nodes')
        for popname, df in nodes_dfs.items():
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


def write_edges(edges_dfs, filepath):
    with h5py.File(filepath, 'w') as upper:
        hfile = upper.create_group('edges')
        for popname, df in edges_dfs.items():
            pop_group = hfile.create_group(popname)
            zero = np.zeros(len(df))
            pop_group.create_dataset('edge_type_id', data=zero)
            pop_group.create_dataset('edge_group_index', data=zero)
            pop_group.create_dataset('edge_group_id', data=zero)
            pop_group.create_dataset('edge_id', data=df.index.values)
            pop_group.create_dataset('source_node_id', data=df['@source_node'].values)
            pop_group.create_dataset('target_node_id', data=df['@target_node'].values)
            subgroup = pop_group.create_group('0')
            for col in df.columns:
                if col in ['@source_node', '@target_node']:
                    continue
                subgroup.create_dataset(col, data=df[col].values)


def write_circuit(circuit_dict, circuit_dir, node_sets, **other_attrs):
    nodes_dir = circuit_dir / 'nodes'
    edges_dir = circuit_dir / 'edges'
    nodes_dir.mkdir()
    edges_dir.mkdir()
    node_sets_path = circuit_dir / 'node_sets.json'
    node_sets_path.write_text(json.dumps(node_sets))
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
    (circuit_dir / 'circuit_config.json').write_text(json.dumps(config))
