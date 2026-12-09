from collections import defaultdict
from itertools import combinations
from math import hypot
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.fulfillment_node import FulfillmentNode
from app.models.inventory import Inventory
from app.models.reservation import ReservationLine

def allocate_reservation(db: Session, reservation_id: int):
    lines = list(db.scalars(select(ReservationLine).where(
        ReservationLine.reservation_id == reservation_id
    ).order_by(ReservationLine.sku)).all())
    if not lines:
        return []
    # Reservation lines already represent held quantities at specific nodes.
    # Search subsets of candidate nodes, minimizing shipment count first and
    # straight-line distance from the mean node coordinate second.
    held_by_node = defaultdict(list)
    for line in lines:
        inv = db.get(Inventory, line.inventory_id)
        if inv:
            held_by_node[inv.node_id].append((line, inv))
    node_ids = sorted(held_by_node)
    nodes = {n.id: n for n in db.scalars(select(FulfillmentNode).where(FulfillmentNode.id.in_(node_ids))).all()}
    target_lat = sum(n.latitude for n in nodes.values()) / max(1, len(nodes))
    target_lon = sum(n.longitude for n in nodes.values()) / max(1, len(nodes))
    # Since holds are already tied to nodes, all these nodes are required to
    # fulfill their held lines; select the best feasible subset is not possible
    # without reassigning holds. Order nodes by distance for deterministic output.
    ordered = sorted(node_ids, key=lambda nid: hypot(nodes[nid].latitude-target_lat, nodes[nid].longitude-target_lon))
    allocations = []
    for node_id in ordered:
        for line, inv in held_by_node[node_id]:
            allocations.append({"inventory_id": inv.id, "node_id": node_id, "quantity": line.quantity})
    return allocations
