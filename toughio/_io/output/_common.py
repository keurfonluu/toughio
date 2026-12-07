import numpy as np

from ...core import ConnectionOutput, ElementOutput, GeneratorOutput


def to_output(
    file_type, labels_order, headers, times, labels, data, return_list
) -> (
    ElementOutput
    | ConnectionOutput
    | GeneratorOutput
    | list[ElementOutput | ConnectionOutput | GeneratorOutput]
):
    """Helper function to create output data objects."""
    outputs: list[ElementOutput | ConnectionOutput | GeneratorOutput] = []

    for time, labels_, data_ in zip(times, labels, data):
        values = (
            np.asarray(data_, dtype=float).reshape(-1, len(headers)).T
            if file_type == "generation"
            else np.transpose(data_)
        )
        kwargs = {
            "data": {k: v for k, v in zip(headers, values)},
            "time": time,
            "labels": labels_ if labels_ is not None and len(labels_) else None,
        }

        output_class = {
            "element": ElementOutput,
            "connection": ConnectionOutput,
            "generation": GeneratorOutput,
        }[file_type]
        output = output_class(**kwargs)
        outputs.append(output)

    # Some older versions of TOUGH3 have duplicate connection outputs when running in parallel
    # Fix the outputs here by keeping the first occurence (the other occurrences should hold the same values)
    if file_type == "connection" and len(labels[0]):
        # Check whether there are duplicate connections
        connections = {}
        found_duplicate = False

        output_labels = outputs[0].labels
        assert output_labels is not None
        for i, (c1, c2) in enumerate(output_labels):
            if (c1, c2) in connections:
                connections[(c1, c2)].append(i)
                found_duplicate = True

            else:
                connections[(c1, c2)] = [i]

        if found_duplicate:
            outputs = [
                ConnectionOutput(
                    data={
                        k: np.array([v[idx[0]] for idx in connections.values()])
                        for k, v in output.data.items()
                    },
                    time=output.time,
                    labels=list(connections),
                )
                for output in outputs
            ]

    if file_type in {"element", "generation"} and labels_order is not None:
        if file_type == "generation":
            ordered_labels = np.asarray(labels_order)

            if ordered_labels.ndim != 2 or ordered_labels.shape[1] != 2:
                raise ValueError(
                    "generation labels_order must contain element/source pairs"
                )

        ordered_outputs: list[ElementOutput | ConnectionOutput | GeneratorOutput] = []
        for output in outputs:
            ordered_output = output[labels_order]
            if isinstance(ordered_output, dict):
                raise TypeError("labels_order must select a sequence of labels")
            ordered_outputs.append(ordered_output)
        outputs = ordered_outputs

    return outputs if return_list else outputs[0]
