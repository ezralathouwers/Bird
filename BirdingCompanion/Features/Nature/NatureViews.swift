import SwiftUI
import SafariServices

struct NatureGuideView: View {
    @EnvironmentObject private var store: ObservationStore
    @Environment(\.dismiss) private var dismiss
    @State private var query = ""
    private var results: [NatureElement] {
        NatureCatalog.results(query: query, filter: .all, seenIDs: store.seenNatureIDs)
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
            }.padding(20)
            CatalogResultsScroll(resetKey: query) {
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
    var subtitle: String? = nil
    @EnvironmentObject private var store: ObservationStore
    var body: some View {
        HStack(spacing: 12) {
            NatureArtwork(element: element, size: 70)
            VStack(alignment: .leading, spacing: 4) {
                Text(element.dutchName).font(FieldGuideTheme.sans(18))
                Text(subtitle ?? element.scientificName).font(FieldGuideTheme.sans(13)).foregroundStyle(FieldGuideTheme.taupe)
            }.frame(maxWidth: .infinity, alignment: .leading)
            SpeciesLogBadge(status: store.loadError != nil ? .unavailable : store.seenNatureIDs.contains(element.id) ? .logged : .notLogged,
                            speciesName: element.dutchName, diameter: 26)
                .accessibilityLabel(store.loadError != nil ? "Status onbekend" : store.seenNatureIDs.contains(element.id) ? "Gezien" : "Nog niet gezien")
        }.padding(.vertical, 12).frame(minHeight: 72).contentShape(Rectangle())
    }
}

enum NatureTab: String, CaseIterable {
    case overview = "Overzicht", information = "Informatie", birds = "Vogels"
}

struct NatureElementView: View {
    let element: NatureElement
    @EnvironmentObject private var store: ObservationStore
    @Environment(\.dismiss) private var dismiss
    @State private var tab: NatureTab = .overview
    @State private var artworkPage = 0
    @State private var showImages = false
    @State private var error: String?
    private var seen: Bool { store.seenNatureIDs.contains(element.id) }
    private var searchURL: URL {
        var components = URLComponents(string: "https://www.google.com/search")!
        components.queryItems = [URLQueryItem(name: "tbm", value: "isch"), URLQueryItem(name: "q", value: element.scientificName)]
        return components.url!
    }
    var body: some View {
        VStack(spacing: 0) {
            header.fixedSize(horizontal: false, vertical: true)
            Group {
                switch tab {
                case .overview:
                    NatureArtworkPager(element: element, page: $artworkPage)
                case .information:
                    CatalogResultsScroll(resetKey: element.id + "-information") {
                        information.padding(20).padding(.bottom, 104)
                    }
                case .birds:
                    CatalogResultsScroll(resetKey: element.id + "-birds") {
                        birds.padding(20).padding(.bottom, 104)
                    }
                }
            }.frame(maxWidth: .infinity, maxHeight: .infinity)
        }.background(FieldGuideTheme.ivory).foregroundStyle(FieldGuideTheme.charcoal)
            .navigationTitle("").navigationBarBackButtonHidden(true)
            .toolbar(.hidden, for: .navigationBar)
            .sheet(isPresented: $showImages) {
                NavigationStack {
                    NatureImageSearch(url: searchURL).ignoresSafeArea(edges: .bottom)
                        .navigationTitle("Google Afbeeldingen").navigationBarTitleDisplayMode(.inline)
                        .toolbar { ToolbarItem(placement: .confirmationAction) { Button("Sluiten") { showImages = false } } }
                }
            }
            .alert("Status niet opgeslagen", isPresented: Binding(get: { error != nil }, set: { if !$0 { error = nil } })) {
                Button("Sluiten", role: .cancel) { error = nil }
            } message: { Text(error ?? "") }
    }
    private var header: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(spacing: 0) {
                SpeciesBackButton { dismiss() }
                Spacer(minLength: 0)
                RoundAction(symbol: "photo", label: "Zoek afbeeldingen van \(element.dutchName) op Google") { showImages = true }
            }.offset(y: 4)
            HStack(alignment: .top, spacing: 12) {
                VStack(alignment: .leading, spacing: 3) {
                    Text(element.englishName).font(FieldGuideTheme.sans(15, relativeTo: .subheadline))
                        .fixedSize(horizontal: false, vertical: true)
                    SpeciesDetailTitle(text: element.dutchName).offset(y: 4)
                }.frame(maxWidth: .infinity, alignment: .leading)
                Button {
                    do { try store.setNatureSeen(id: element.id, seen: !seen) }
                    catch { self.error = error.localizedDescription }
                } label: {
                    SpeciesLogBadge(status: store.loadError != nil ? .unavailable : seen ? .logged : .notLogged,
                                    speciesName: element.dutchName)
                }.buttonStyle(.plain).padding(.top, 20).disabled(store.loadError != nil)
                    .accessibilityLabel("\(element.dutchName): \(seen ? "gezien" : "nog niet gezien")")
                    .accessibilityHint(seen ? "Tik om weer als nog niet gezien te markeren" : "Tik om als gezien te markeren")
            }
            NatureTabStrip(selection: $tab).padding(.top, 8)
        }.padding(.horizontal, 20).padding(.top, 4).padding(.bottom, 4)
            .background(FieldGuideTheme.ivory)
    }
    private var information: some View {
        VStack(alignment: .leading, spacing: 24) {
            Text(element.scientificName).italic()
            Text("\(element.category) · België en Nederland").font(FieldGuideTheme.sans(13))
            Text(element.summary)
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
        }.font(FieldGuideTheme.sans(16))
    }
    private var birds: some View {
        VStack(alignment: .leading, spacing: 24) {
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
        }.font(FieldGuideTheme.sans(16))
    }
    private func section<Content: View>(_ title: String, @ViewBuilder content: () -> Content) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(title).font(FieldGuideTheme.sans(22, relativeTo: .title2)).accessibilityAddTraits(.isHeader)
            content()
        }.frame(maxWidth: .infinity, alignment: .leading)
    }
}

struct NatureTabStrip: View {
    @Binding var selection: NatureTab
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    var body: some View {
        Group {
            if dynamicTypeSize.isAccessibilitySize {
                VStack(spacing: 0) { tabs }
            } else {
                HStack(spacing: 0) { tabs }
            }
        }
        .padding(.horizontal, 4)
        .frame(maxWidth: .infinity)
        .background {
            RoundedRectangle(cornerRadius: 12)
                .strokeBorder(FieldGuideTheme.charcoal.opacity(0.45), lineWidth: 0.5)
                .padding(.vertical, dynamicTypeSize.isAccessibilitySize ? 0 : 5)
        }
    }

    private var tabs: some View {
        ForEach(NatureTab.allCases, id: \.self) { tab in
            Button { selection = tab } label: {
                Text(tab.rawValue.uppercased())
                    .font(FieldGuideTheme.sans(12, relativeTo: .caption))
                    .tracking(1.1)
                    .lineLimit(1).minimumScaleFactor(0.75)
                    .padding(.horizontal, 8).padding(.vertical, 6)
                    .frame(maxWidth: .infinity)
                    .background(selection == tab ? FieldGuideTheme.beige : .clear,
                                in: RoundedRectangle(cornerRadius: 8))
                    .frame(minHeight: 44)
                    .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityAddTraits(selection == tab ? [.isSelected] : [])
        }
    }
}

struct BirdNatureRelations: View {
    let species: Species
    private var plants: [NatureElement] { NatureCatalog.forBird(species.id) }
    var body: some View {
        if !plants.isEmpty {
            VStack(alignment: .leading, spacing: 0) {
                ForEach(plants) { plant in
                    NavigationLink { NatureElementView(element: plant) } label: {
                        NatureElementRow(element: plant, subtitle: plant.relations
                            .filter { $0.speciesID == species.id }.map(\.kind).joined(separator: " · "))
                    }.buttonStyle(.plain)
                    Divider()
                }
            }
        }
    }
}

private struct NatureArtworkPager: View {
    let element: NatureElement
    @Binding var page: Int
    private var slides: [String] {
        element.overviewArtworkNames.filter { UIImage(named: $0) != nil }
    }
    var body: some View {
        GeometryReader { geometry in
            if slides.isEmpty {
                ArtworkPlaceholder(hero: true, accessibilityDescription: "Illustratie van \(element.dutchName) ontbreekt")
            } else {
                TabView(selection: $page) {
                    ForEach(Array(slides.enumerated()), id: \.element) { index, name in
                        Image(name).resizable().scaledToFit()
                            .frame(width: geometry.size.width, height: max(0, geometry.size.height - 32), alignment: .bottom)
                            .frame(width: geometry.size.width, height: geometry.size.height, alignment: .top)
                            .tag(index)
                            .accessibilityLabel("\(name.hasSuffix("-dynamic") ? "Volledige plant" : "Tak met bladeren en vruchten of bloesem") van \(element.dutchName), afbeelding \(index + 1) van \(slides.count)")
                    }
                }.tabViewStyle(.page(indexDisplayMode: .never))
                    .accessibilityHint(slides.count > 1 ? "Veeg naar links of rechts voor de andere illustratie" : "")
                    .accessibilityAdjustableAction { direction in
                        guard slides.count > 1 else { return }
                        if direction == .increment { page = (page + 1) % slides.count }
                        else if direction == .decrement { page = (page - 1 + slides.count) % slides.count }
                    }
            }
        }.id(element.id)
    }
}

private struct NatureArtwork: View {
    let element: NatureElement?
    let size: CGFloat
    var body: some View {
        Group {
            if let element, UIImage(named: element.leafArtworkName) != nil {
                Image(element.leafArtworkName).resizable().scaledToFit()
            } else {
                Image(systemName: "leaf").font(.system(size: 30, weight: .ultraLight))
            }
        }.frame(width: size, height: size).accessibilityLabel("Blad van \(element?.dutchName ?? "een plant")")
    }
}

private struct NatureImageSearch: UIViewControllerRepresentable {
    let url: URL
    func makeUIViewController(context: Context) -> SFSafariViewController { SFSafariViewController(url: url) }
    func updateUIViewController(_ controller: SFSafariViewController, context: Context) {}
}

struct NatureSourceCredits: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 20) {
            Text("Bomen en struiken").font(FieldGuideTheme.sans(20, relativeTo: .title3))
            Text("Natuurverbanden: oorspronkelijke Nederlandse samenvattingen met onderstaande plantbronnen. Botanische illustraties rechtstreeks gemaakt met de ChatGPT-beeldgenerator; geen externe foto's overgenomen.")
            ForEach(NatureCatalog.elements) { plant in
                VStack(alignment: .leading, spacing: 6) {
                    Text(plant.dutchName).font(FieldGuideTheme.sans(17, relativeTo: .headline))
                    ForEach(plant.sources, id: \.url) { source in
                        Link(source.title, destination: source.url).frame(minHeight: 44)
                    }
                }
            }
        }
    }
}
