PAGE_SIZE = 1024
PAGE_TABLE = {0: 5, 1: 2, 2: 9, 3: 1}
SEGMENT_TABLE = {0: (1000, 400), 1: (2200, 300), 2: (500, 150)}  # {segment: (base, limit)}

PAGED_ADDRESSES = [260, 1500, 3000, 5000]
SEGMENTED_ADDRESSES = [(0, 150), (1, 350), (2, 100)]


def translate_paged(logical_address):
    page_number = logical_address // PAGE_SIZE
    offset = logical_address % PAGE_SIZE
    if page_number not in PAGE_TABLE:
        return None, f"PAGE FAULT: page {page_number} (from address {logical_address}) is not in the page table."
    frame = PAGE_TABLE[page_number]
    physical_address = frame * PAGE_SIZE + offset
    return physical_address, (f"address {logical_address} -> page {page_number}, offset {offset} "
                               f"-> frame {frame} -> physical address {physical_address}")


def translate_segmented(segment, offset):
    if segment not in SEGMENT_TABLE:
        return None, f"SEGMENTATION FAULT: segment {segment} does not exist."
    base, limit = SEGMENT_TABLE[segment]
    if offset >= limit:
        return None, (f"SEGMENTATION FAULT: offset {offset} >= limit {limit} for segment {segment} "
                       f"(address (segment={segment}, offset={offset})).")
    physical_address = base + offset
    return physical_address, (f"(segment={segment}, offset={offset}) -> base {base} + offset {offset} "
                               f"-> physical address {physical_address}")


if __name__ == "__main__":
    print("=== Paged address translation ===")
    paged_results = {}
    for addr in PAGED_ADDRESSES:
        phys, msg = translate_paged(addr)
        paged_results[addr] = phys
        print(msg)

    print("\n=== Segmented address translation ===")
    seg_results = {}
    for seg, off in SEGMENTED_ADDRESSES:
        phys, msg = translate_segmented(seg, off)
        seg_results[(seg, off)] = phys
        print(msg)

    print("\n=== Verification against expected acceptance-criteria values ===")
    expected_paged = {260: 5380, 1500: 2524, 3000: 10168, 5000: None}
    expected_segmented = {(0, 150): 1150, (1, 350): None, (2, 100): 600}

    assert paged_results == expected_paged, (paged_results, expected_paged)
    assert seg_results == expected_segmented, (seg_results, expected_segmented)
    print("All Task 7 acceptance conditions confirmed.")
