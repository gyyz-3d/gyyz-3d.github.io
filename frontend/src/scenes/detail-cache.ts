// A viewer owns at most one compact GLB per visited zone. Only the active
// zone and its last neighbour need decoded geometry for quick backtracking.
export class DetailCache<Model> {
  private readonly decoded = new Map<string, Model>();
  private readonly files = new Map<string, ArrayBuffer>();

  constructor(private readonly release: (model: Model) => void) {}

  model(zone: string) {
    const group = this.decoded.get(zone);
    if (group !== undefined) {
      this.decoded.delete(zone);
      this.decoded.set(zone, group);
    }
    return group;
  }

  bytes(zone: string) {
    return this.files.get(zone);
  }

  // Only remember a zone after validation and successful display.
  remember(zone: string, bytes: ArrayBuffer, group: Model) {
    this.files.set(zone, bytes);
    this.decoded.set(zone, group);
    if (this.decoded.size > 2) {
      const [oldest, previous] = this.decoded.entries().next().value!;
      this.decoded.delete(oldest);
      this.release(previous);
    }
  }

  forget(zone: string) {
    this.files.delete(zone);
    this.decoded.delete(zone);
  }

  clear() {
    this.files.clear();
    for (const group of this.decoded.values()) this.release(group);
    this.decoded.clear();
  }
}
