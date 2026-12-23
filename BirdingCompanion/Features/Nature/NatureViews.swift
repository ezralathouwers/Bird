import SwiftUI

struct NatureDiscoveryCard: View {
    var body: some View {
        NavigationLink {
            NatureGuideView()
        } label: {
            HStack(spacing: 16) {
                NatureArtwork(element: NatureCatalog.elements.first { $0.id == "nature:quercus-robur" }, size: 62)
                VStack(alignment: .leading, spacing: 5) {
                    Text("Natuurverbanden").font(FieldGuideTheme.sans(20, relativeTo: .title3))
                    Text("Bomen, struiken en hun vogels").font(FieldGuideTheme.sans(14))
                }.frame(maxWidth: .infinity, alignment: .leading)
                Image(systemName: "chevron.right").font(.system(size: 16, weight: .light))
            }.padding(16).background(FieldGuideTheme.beige.opacity(0.35), in: RoundedRectangle(cornerRadius: 18))
        }.buttonStyle(.plain)
    }
}

struct NatureGuideView: View {
    @EnvironmentObject private var store: ObservationStore
    @Environment(\.dismiss) private var dismiss
    @State private var query = ""
    @State private var filter: NatureSeenFilter = .all
    private var results: [NatureElement] {
        NatureCatalog.results(query: query, filter: filter, seenIDs: store.seenNatureIDs)
    }
    var body: some View {
        VStack(spacing: 0) {
            CenteredPageHeader(title: "Natuurverbanden") { dismiss() }
            VStack(alignment: .leading, spacing: 14) {
                Text("Bomen en struiken").font(FieldGuideTheme.sans(28, relativeTo: .title))
                    .accessibilityAddTraits(.isHeader)
                Group {
                    if store.loadError == nil {
                        Text("België en Nederland · \(NatureCatalog.elements.filter { store.seenNatureIDs.contains($0.id) }.count) van \(NatureCatalog.elements.count) gezien")
                    } else {
                        Text("België en Nederland · Gezien-status niet beschikbaar")
                    }
                }.font(FieldGuideTheme.sans(14))
                BirdTextField("Zoek een boom of struik", text: $query)
                    .modifier(RoundedSearchField()).autocorrectionDisabled()
                    .accessibilityLabel("Zoek op Nederlandse, Engelse of wetenschappelijke naam")
                Picker("Gezien-status", selection: $filter) {
                    ForEach(NatureSeenFilter.allCases, id: \.self) { Text($0.rawValue).tag($0) }
                }.pickerStyle(.segmented).disabled(store.loadError != nil)
            }.padding(20)
            CatalogResultsScroll(resetKey: query + filter.rawValue) {
                LazyVStack(alignment: .leading, spacing: 0) {
                    if let error = store.loadError { Text(error).padding(.bottom, 16) }
                    if NatureCatalog.elements.isEmpty { Text("De natuurgids kon niet worden geladen.") }
                    else if results.isEmpty { Text("Geen bomen of struiken gevonden voor deze keuze.") }
                    ForEach(results) { plant in
                        NavigationLink { NatureElementView(element: plant) } label: {
                            NatureElementRow(element: plant)
                        }.buttonStyle(.plain)
                        Divider()
                    }
                }.padding(.horizontal, 20).padding(.bottom, 114)
            }
        }.background(FieldGuideTheme.ivory).foregroundStyle(FieldGuideTheme.charcoal)
            .toolbar(.hidden, for: .navigationBar)
    }
}

private struct NatureElementRow: View {
    let element: NatureElement
    @EnvironmentObject private var store: ObservationStore
    var body: some View {
        HStack(spacing: 12) {
            NatureArtwork(element: element, size: 70)
            VStack(alignment: .leading, spacing: 4) {
                Text(element.dutchName).font(FieldGuideTheme.sans(18))
                Text(element.scientificName).font(FieldGuideTheme.sans(13)).foregroundStyle(FieldGuideTheme.taupe)
            }.frame(maxWidth: .infinity, alignment: .leading)
            SpeciesLogBadge(status: store.loadError != nil ? .unavailable : store.seenNatureIDs.contains(element.id) ? .logged : .notLogged,
                            speciesName: element.dutchName, diameter: 26)
                .accessibilityLabel(store.loadError != nil ? "Status onbekend" : store.seenNatureIDs.contains(element.id) ? "Gezien" : "Nog niet gezien")
        }.padding(.vertical, 12).frame(minHeight: 72).contentShape(Rectangle())
    }
}

struct NatureElementView: View {
    let element: NatureElement
    @EnvironmentObject private var store: ObservationStore
    @Environment(\.dismiss) private var dismiss
    @State private var error: String?
    private var seen: Bool { store.seenNatureIDs.contains(element.id) }
    var body: some View {
        VStack(spacing: 0) {
            CenteredPageHeader(title: element.dutchName) { dismiss() }
            CatalogResultsScroll(resetKey: element.id) {
                VStack(alignment: .leading, spacing: 24) {
                    NatureArtwork(element: element, size: 240).frame(maxWidth: .infinity)
                    VStack(alignment: .leading, spacing: 8) {
                        Text(element.englishName).font(FieldGuideTheme.sans(14))
                        Text(element.scientificName).font(FieldGuideTheme.sans(16)).italic()
                        Text("\(element.category) · België en Nederland").font(FieldGuideTheme.sans(13))
                        Text(element.summary)
                    }
                    Button {
                        do { try store.setNatureSeen(id: element.id, seen: !seen) }
                        catch { self.error = error.localizedDescription }
                    } label: {
                        HStack {
                            SpeciesLogBadge(status: seen ? .logged : .notLogged, speciesName: element.dutchName, diameter: 26)
                            Text(seen ? "Gezien" : "Nog niet gezien")
                            Spacer()
                            Text(seen ? "Wijzig" : "Markeer als gezien").font(FieldGuideTheme.sans(13))
                        }.padding(14).frame(minHeight: 48)
                            .background(FieldGuideTheme.beige.opacity(0.5), in: RoundedRectangle(cornerRadius: 14))
                    }.buttonStyle(.plain).disabled(store.loadError != nil)
                        .accessibilityLabel("\(element.dutchName): \(seen ? "gezien" : "nog niet gezien")")
                        .accessibilityHint(seen ? "Tik om weer als nog niet gezien te markeren" : "Tik om als gezien te markeren")
                    if let first = store.natureSeen.first(where: { $0.id == element.id }) {
                        Text("Gemarkeerd op \(first.seenAt.formatted(date: .abbreviated, time: .omitted))")
                            .font(FieldGuideTheme.sans(13))
                    }
                    if let loadError = store.loadError { Text(loadError) }
                    section("Herkennen") {
                        ForEach(element.recognition, id: \.self) { Text("• " + $0) }
                        Text(element.confusion).font(FieldGuideTheme.sans(14)).foregroundStyle(FieldGuideTheme.taupe)
                    }
                    section("Door het jaar") {
                        ForEach(element.seasons, id: \.title) { season in
                            VStack(alignment: .leading, spacing: 5) {
                                Text(season.title).font(FieldGuideTheme.sans(17, relativeTo: .headline))
                                Text(season.detail)
                            }
                        }
                        Text("Periodes zijn indicatief voor België en Nederland en verschuiven met het weer.")
                            .font(FieldGuideTheme.sans(13))
                    }
                    section("Welke vogels vind je hierbij?") {
                        Text("Deze verbanden helpen je gericht zoeken; ze voorspellen niet welke vogels er nu aanwezig zijn.")
                            .font(FieldGuideTheme.sans(13))
                        ForEach(element.relations) { relation in
                            if let bird = SpeciesGuideCatalog.species.first(where: { $0.id == relation.speciesID }) {
                                NavigationLink { SpeciesDetailView(species: bird) } label: {
                                    HStack(alignment: .top, spacing: 12) {
                                        PrimaryBirdArtwork(species: bird).frame(width: 56, height: 56)
                                        VStack(alignment: .leading, spacing: 5) {
                                            Text(bird.dutchName).font(FieldGuideTheme.sans(18))
                                            Text(relation.kind.uppercased()).font(FieldGuideTheme.sans(11))
                                            Text(relation.detail).font(FieldGuideTheme.sans(14))
                                        }.frame(maxWidth: .infinity, alignment: .leading)
                                        Image(systemName: "chevron.right").font(.system(size: 14, weight: .light))
                                    }.padding(.vertical, 8).contentShape(Rectangle())
                                }.buttonStyle(.plain)
                            }
                        }
                    }
                    section("Bronnen") {
                        ForEach(element.sources, id: \.url) { source in
                            Link(source.title, destination: source.url).frame(minHeight: 44)
                        }
                    }
                }.font(FieldGuideTheme.sans(16)).padding(20).padding(.bottom, 114)
            }
        }.background(FieldGuideTheme.ivory).foregroundStyle(FieldGuideTheme.charcoal)
            .toolbar(.hidden, for: .navigationBar)
            .alert("Status niet opgeslagen", isPresented: Binding(get: { error != nil }, set: { if !$0 { error = nil } })) {
                Button("Sluiten", role: .cancel) { error = nil }
            } message: { Text(error ?? "") }
    }
    private func section<Content: View>(_ title: String, @ViewBuilder content: () -> Content) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(title).font(FieldGuideTheme.sans(22, relativeTo: .title2)).accessibilityAddTraits(.isHeader)
            content()
        }.frame(maxWidth: .infinity, alignment: .leading)
    }
}

struct BirdNatureRelations: View {
    let species: Species
    private var plants: [NatureElement] { NatureCatalog.forBird(species.id) }
    var body: some View {
        if !plants.isEmpty {
            VStack(alignment: .leading, spacing: 12) {
                Text("Natuurverbanden").font(FieldGuideTheme.sans(22, relativeTo: .title2)).accessibilityAddTraits(.isHeader)
                ForEach(plants) { plant in
                    NavigationLink { NatureElementView(element: plant) } label: {
                        VStack(alignment: .leading, spacing: 4) {
                            NatureElementRow(element: plant)
                            Text(plant.relations.filter { $0.speciesID == species.id }.map(\.kind).joined(separator: " · "))
                                .font(FieldGuideTheme.sans(13))
                        }
                    }.buttonStyle(.plain)
                    Divider()
                }
            }
        }
    }
}

private struct NatureArtwork: View {
    let element: NatureElement?
    let size: CGFloat
    var body: some View {
        Group {
            if let element, UIImage(named: element.artworkName) != nil {
                Image(element.artworkName).resizable().scaledToFit()
            } else {
                VStack {
                    Image(systemName: "leaf").font(.system(size: 30, weight: .ultraLight))
                    Text("Illustratie ontbreekt").font(FieldGuideTheme.sans(10))
                }
            }
        }.frame(width: size, height: size).accessibilityLabel("Illustratie van \(element?.dutchName ?? "een plant")")
    }
}
