import sonata_writer as write_sonata
import bluepysnap as bp
import json
import pandas as pd


def test_write_nodes(tmp_path):
    nodes = pd.DataFrame({
        'model_type': 'glif_cond',
        'region': 'VISp',
        'banana': [1, 2, 3, 4, 5],
        'node_ids': range(5)
    }).set_index('node_ids')
    write_sonata.write_nodes({'VISp_neurons': nodes}, tmp_path / 'nodes.h5')
    (tmp_path / 'node_sets.json').write_text(json.dumps({}))
    config = {                                                                                                                 
        "version": 2,                                                                                                   
        "manifest": {                                                                                                   
        "$BASE_DIR": str(tmp_path)                                                                                              
        },                                                                                                              
        "node_sets_file": "$BASE_DIR/node_sets.json",                                                                   
        "networks": {                                                                                                   
            "nodes": [                                                                                     
                {                                                                                                           
                "nodes_file": "$BASE_DIR/nodes.h5",                                           
                "populations": {                                                                                          
                    "VISp_neurons": {
                        'type': 'glif_cond'                                                                                                                                                                                                                                                                      
                    }                                                                                                       
                }                                                                       
                }],
            'edges': [],
        }
    }
    config_path = (tmp_path / 'circuit_config.json')
    config_path.write_text(json.dumps(config))
    pd.testing.assert_frame_equal(
        bp.Circuit(config_path).nodes['VISp_neurons'].get().sort_index(axis=1),
        nodes.sort_index(axis=1)
    )

def test_write_nodes_bool(tmp_path):
    nodes = pd.DataFrame({
        'model_type': 'glif_cond',
        'region': 'VISp',
        'banana': True,
        'node_ids': range(5)
    }).set_index('node_ids')
    write_sonata.write_nodes({'VISp_neurons': nodes}, tmp_path / 'nodes.h5')
    (tmp_path / 'node_sets.json').write_text(json.dumps({}))
    config = {                                                                                                                 
        "version": 2,                                                                                                   
        "manifest": {                                                                                                   
        "$BASE_DIR": str(tmp_path)                                                                                              
        },                                                                                                              
        "node_sets_file": "$BASE_DIR/node_sets.json",                                                                   
        "networks": {                                                                                                   
            "nodes": [                                                                                     
                {                                                                                                           
                "nodes_file": "$BASE_DIR/nodes.h5",                                           
                "populations": {                                                                                          
                    "VISp_neurons": {
                        'type': 'glif_cond'                                                                                                                                                                                                                                                                      
                    }                                                                                                       
                }                                                                       
                }],
            'edges': [],
        }
    }
    config_path = (tmp_path / 'circuit_config.json')
    config_path.write_text(json.dumps(config))
    nodes['banana'] = nodes['banana'].astype('int8')
    pd.testing.assert_frame_equal(
        bp.Circuit(config_path).nodes['VISp_neurons'].get().sort_index(axis=1),
        nodes.sort_index(axis=1)
    )


def test_write_edges(tmp_path):
    nodes = pd.DataFrame({
        'model_type': 'glif_cond',
        'region': 'VISp',
        'banana': [1, 2, 3, 4, 5],
        'node_ids': range(5)
    }).set_index('node_ids')
    write_sonata.write_nodes({'VISp_neurons': nodes}, tmp_path / 'nodes.h5')
    (tmp_path / 'node_sets.json').write_text(json.dumps({}))

    edges = pd.DataFrame({
        'synapse_model': 'tsodyks2_synapse',
        'weight': [1, 2, 3, 4, 5, 6],
        '@source_node': [2, 2, 3, 4, 5, 5],
        '@target_node': [1, 1, 1, 1, 1, 1],
    })
    write_sonata.write_edges({'VISp__VISp': edges}, tmp_path / 'edges.h5')
    config = {                                                                                                                 
        "version": 2,                                                                                                   
        "manifest": {                                                                                                   
        "$BASE_DIR": str(tmp_path)                                                                                              
        },                                                                                                              
        "node_sets_file": "$BASE_DIR/node_sets.json",                                                                   
        "networks": {                                                                                                   
            "nodes": [                                                                                     
                {                                                                                                           
                "nodes_file": "$BASE_DIR/nodes.h5",                                           
                "populations": {                                                                                          
                    "VISp_neurons": {
                        'type': 'glif_cond'                                                                                                                                                                                                                                                                      
                    }                                                                                                       
                }                                                                       
                }],
            'edges': [{
                "edges_file": "$BASE_DIR/edges.h5"\
,               "populations": {                                                                                          
                    "VISp__VISp": {                                                       
                        "type": "chemical",                                                                                   
                        }
                }
            }],
        }
    }
    config_path = (tmp_path / 'circuit_config.json')
    config_path.write_text(json.dumps(config))
    epo = bp.Circuit(config_path).edges['VISp__VISp']
    loaded = epo.get(epo.ids(), properties=epo.property_names).sort_index(axis=1)
    print(loaded)
    pd.testing.assert_frame_equal(
        loaded,
        edges.sort_index(axis=1)
    )


def test_write_circuit(tmp_path):
    nodes = pd.DataFrame({
        'model_type': 'glif_cond',
        'region': 'VISp',
        'banana': [1, 2, 3, 4, 5],
        'node_ids': range(5)
    }).set_index('node_ids')


    edges = pd.DataFrame({
        'synapse_model': 'tsodyks2_synapse',
        'weight': [1, 2, 3, 4, 5, 6],
        '@source_node': [2, 2, 3, 4, 5, 5],
        '@target_node': [1, 1, 1, 1, 1, 1],
    })
    write_sonata.write_circuit({
        'VISp': nodes,
        ('VISp', 'VISp'): edges}, 
        tmp_path,
        node_sets={'ns': {'node_id': [1, 2]}},
        atlas='/path/to/atlas/',
        random_other='something')

    assert (tmp_path / 'nodes' / 'VISp.h5').exists()
    assert (tmp_path / 'edges' / 'VISp__VISp__chemical_synapse.h5').exists()
    config_path = tmp_path / 'circuit_config.json'
    circuit = bp.Circuit(config_path)                                                                                       

    epo = bp.Circuit(config_path).edges['VISp__VISp__chemical_synapse']
    loaded = epo.get(epo.ids(), properties=epo.property_names).sort_index(axis=1)

    pd.testing.assert_frame_equal(
        loaded,
        edges.sort_index(axis=1)
    )
    pd.testing.assert_frame_equal(
        circuit.nodes['VISp'].get().sort_index(axis=1),
        nodes.sort_index(axis=1)
    )
    assert all(circuit.nodes['VISp'].ids('ns') == [1, 2])
    config = json.loads(config_path.read_text())
    assert config['atlas'] == '/path/to/atlas/'
    assert config['random_other'] == 'something'


def test_write_categorical(tmp_path):
    nodes = pd.DataFrame({
        'model_type': 'glif_cond',
        'region': 'VISp',
        'banana': pd.Series(
            ['curved', 'straight', 'yellow', 'orange', 'tasty'],
            dtype='category'),
        'node_ids': range(5)
    }).set_index('node_ids')
    write_sonata.write_nodes({'VISp_neurons': nodes}, tmp_path / 'nodes.h5')
    (tmp_path / 'node_sets.json').write_text(json.dumps({}))
    config = {                                                                                                                 
        "version": 2,                                                                                                   
        "manifest": {                                                                                                   
        "$BASE_DIR": str(tmp_path)                                                                                              
        },                                                                                                              
        "node_sets_file": "$BASE_DIR/node_sets.json",                                                                   
        "networks": {                                                                                                   
            "nodes": [                                                                                     
                {                                                                                                           
                "nodes_file": "$BASE_DIR/nodes.h5",                                           
                "populations": {                                                                                          
                    "VISp_neurons": {
                        'type': 'glif_cond'                                                                                                                                                                                                                                                                      
                    }                                                                                                       
                }                                                                       
                }],
            'edges': [],
        }
    }
    config_path = (tmp_path / 'circuit_config.json')
    config_path.write_text(json.dumps(config))
    nodes['banana'] = nodes['banana'].astype(str)
    pd.testing.assert_frame_equal(
        bp.Circuit(config_path).nodes['VISp_neurons'].get().sort_index(axis=1),
        nodes.sort_index(axis=1)
    )

"""
def test_bug(tmp_path):
    circ = bp.Circuit('/work/lnmc/visual_cortex/VISp/sonata/circuit_config.json')
    for npop in circ.nodes.population_names:
        df = circ.nodes[npop].get()
        (tmp_path / npop).mkdir()
        try:
            write_sonata.write_circuit({npop: df}, tmp_path / npop, node_sets={})
        except TypeError:
            pass
            #import pdb; pdb.set_trace()
    return
"""