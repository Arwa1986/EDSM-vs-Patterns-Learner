def bias_merging_score (ds, exp_map, graph_after_merge):

    sets = ds.get_sets()
    for set in sets.items():
        target, sources = set
        if len(sources) > 1:
            in_trans = graph_after_merge.get_incoming_transitions(target)
            out_trans = graph_after_merge.get_outgoing_transitions_for_state(target)

            for it in in_trans:
                if it.label in exp_map.keys():
                    for ot in out_trans:
                        if ot.label in exp_map[it.label]['followed_by'].keys():
                            increase_score(ds, exp_map[it.label]['followed_by'][ot.label])
                        if ot.label in exp_map[it.label]['not_followed_by']:
                            decrease_score(ds, exp_map[it.label]['percentage_of_appearance'])

def increase_score(ds, percentage):
    INCREASE_BY = ds.merging_score *(percentage/100)
    ds.biased_merging_score +=INCREASE_BY

def decrease_score(ds, percentage):
    DECREASE_BY = ds.merging_score * (percentage / 100)
    ds.biased_merging_score -= DECREASE_BY