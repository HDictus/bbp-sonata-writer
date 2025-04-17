bbp-sonata-writer
=================

Turns dataframes into SONATA node, edge, and circuit config files.
presently requires loading whole dataframe into memory, reccomended for testing and small circuits only.

!!!!!!!!!IMPORTANT!!!!!!!!!!
Its outputs have not yet been tested for compatibility with neurodamus for simulations.


usage
-----
You can create a SONATA node file containing the population 'VISp_neurons' from a dataframe of node properties like this:
```
sonata_writer.write_nodes({'VISp_neurons': VISp_dataframe}, '/path/to/nodes.h5')
```
It is possible, but not reccomended, to store multiple node populations in a single node file.


To create an edge file is similar:
```
sonata_writer.write_edges({'VISp_neurons__VISp_neuron__chemical_synapse': edges_df}, '/path/to/edges.h5')
```
Note that edges_df must contain '@source_node', and '@target_node' for the source and target node ids.
This is consistent with the format with which bluepysnap loads sonata edge files.

You can write a full circuit to a directory with.

```
circuit_dict = {
    'VISp_neurons': VISp_dataframe,
    'LGd_neurons': projections_nodes,
    ('VISp_neurons', 'VISp_neurons'): local_edges,
    ('LGd_neurons', 'VISp_neurons'): projections_edges}

sonata_writer.write_circuit(
    circuit_dict,
    Path('/path/to/circuit_dir/'),
    node_sets=node_sets_dict,
    **other_attributes,
)
```
for the time being, edge files are assumed to be chemical synapses.
