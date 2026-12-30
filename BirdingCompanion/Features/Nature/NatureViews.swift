import SwiftUI
import UIKit
import CoreFoundation
import SafariServices

struct NatureGuideView: View {
    @EnvironmentObject private var store: ObservationStore
    @Environment(\.dismiss) private var dismiss
    @State private var query = ""
    @State private var showSearch = false
    @State private var category: NatureCategory = .plants
    @FocusState private var searchFocused: Bool
    private var results: [NatureElement] {
        NatureCatalog.results(query: query, filter: .all, seenIDs: store.seenNatureIDs)
    }
    var body: some View {
        VStack(spacing: 0) {
            CenteredPageHeader(title: "Natuurverbanden") { dismiss() }
            VStack(alignment: .leading, spacing: 20) {
                HStack(spacing: 8) {
                    ForEach(NatureCategory.allCases, id: \.self) { choice in
                        Button { category = choice; query = "" } label: {
                            NatureCategoryMark(category: choice).stroke(style: FieldGuideTheme.navigationStroke)
                                .frame(width: 22, height: 22).frame(width: 44, height: 44)
                                .foregroundStyle(category == choice ? FieldGuideTheme.ivory : FieldGuideTheme.charcoal)
                                .background(category == choice ? FieldGuideTheme.charcoal : FieldGuideTheme.beige, in: Circle())
                        }.buttonStyle(.plain).accessibilityLabel(choice.label)
                            .accessibilityAddTraits(category == choice ? [.isSelected] : [])
                    }
                    Spacer(minLength: 0)
                }
                if showSearch {
                    BirdTextField("Zoek in " + category.label.lowercased(), text: $query)
                        .modifier(RoundedSearchField()).autocorrectionDisabled()
                        .focused($searchFocused).accessibilityLabel("Zoek in " + category.label.lowercased())
                }
            }.padding(20)
            CatalogResultsScroll(resetKey: category.rawValue + query) {
                LazyVStack(alignment: .leading, spacing: 0) {
                    if let error = store.loadError { Text(error).padding(.bottom, 16) }
                    switch category {
                    case .plants:
                        if NatureCatalog.elements.isEmpty { Text("De natuurgids kon niet worden geladen.") }
                        else if results.isEmpty { Text("Geen bomen of planten gevonden.") }
                        ForEach(results) { plant in
                            NavigationLink { NatureElementView(element: plant) } label: {
                                NatureElementRow(element: plant)
                            }.buttonStyle(.plain)
                            Divider()
                        }
                    case .food:
                        if NatureContextCatalog.foods.isEmpty { Text("De voedingsgids kon niet worden geladen.") }
                        let foods = NatureContextCatalog.foods.filter { NatureContextCatalog.matches(query, values: [$0.name, $0.summary]) }
                        if !NatureContextCatalog.foods.isEmpty && foods.isEmpty { Text("Geen voedseltypes gevonden.") }
                        ForEach(foods) { food in
                            NavigationLink {
                                NatureBirdListView(title: food.name, speciesIDs: Set(food.speciesIDs))
                            } label: { NatureFoodRow(food: food) }.buttonStyle(.plain)
                            Divider()
                        }
                    case .habitats:
                        if let error = HabitatSceneCatalog.loadError { Text(error) }
                        let scenes = HabitatSceneCatalog.scenes.filter { NatureContextCatalog.matches(query, values: [$0.name, $0.group]) }
                            .sorted { $0.name.localizedStandardCompare($1.name) == .orderedAscending }
                        if HabitatSceneCatalog.loadError == nil && scenes.isEmpty { Text("Geen leefomgevingen gevonden.") }
                        ForEach(scenes) { scene in
                            NavigationLink {
                                NatureBirdListView(title: scene.name, speciesIDs: NatureBirdLinks.habitatSpecies(scene.id))
                            } label: { NatureHabitatRow(scene: scene) }.buttonStyle(.plain)
                            Divider()
                        }
                    }
                }.padding(.horizontal, category == .habitats ? 0 : 20).padding(.bottom, 114)
            }
        }.background(FieldGuideTheme.ivory).foregroundStyle(FieldGuideTheme.charcoal)
            .toolbar(.hidden, for: .navigationBar)
            .overlay(alignment: .topTrailing) {
                Button { showSearch.toggle() } label: {
                    Group {
                        if showSearch { Image(systemName: "xmark").font(.system(size: 22, weight: .ultraLight)) }
                        else { FineSearchMark().stroke(style: FieldGuideTheme.navigationStroke).frame(width: 22, height: 22) }
                    }.frame(width: 44, height: 44)
                        .background(FieldGuideTheme.searchControlBackground, in: Circle())
                }.buttonStyle(.plain).foregroundStyle(FieldGuideTheme.mutedIcon)
                    .padding(.trailing, 20).padding(.top, 8)
                    .accessibilityLabel(showSearch ? "Sluit zoeker" : "Zoek in " + category.label.lowercased())
            }
            .onChange(of: showSearch) { _, shown in
                searchFocused = shown
                if !shown { query = "" }
            }
    }
}

// One outline stroke keeps the cap, nut and stalk at the same line weight.
struct NatureAcornMark: Shape {
    func path(in rect: CGRect) -> Path {
        var p = Path()
        let sx = rect.width / 24, sy = rect.height / 24
        func point(_ x: CGFloat, _ y: CGFloat) -> CGPoint {
            CGPoint(x: rect.minX + x * sx, y: rect.minY + y * sy)
        }
        p.move(to: point(12, 6))
        p.addQuadCurve(to: point(15, 2), control: point(11, 3))
        p.move(to: point(4, 11))
        p.addCurve(to: point(20, 11), control1: point(4, 4), control2: point(20, 4))
        p.addLine(to: point(4, 11))
        p.move(to: point(5, 11))
        p.addCurve(to: point(12, 22), control1: point(5, 17), control2: point(8, 20))
        p.addCurve(to: point(19, 11), control1: point(16, 20), control2: point(19, 17))
        return p
    }
}

// Each mark uses the same shared stroke, including all interior details.
private struct NatureCategoryMark: Shape {
    let category: NatureCategory
    func path(in rect: CGRect) -> Path {
        var p = Path()
        func q(_ x: CGFloat, _ y: CGFloat) -> CGPoint {
            CGPoint(x: rect.minX + x * rect.width / 24, y: rect.minY + y * rect.height / 24)
        }
        func line(_ x1: CGFloat, _ y1: CGFloat, _ x2: CGFloat, _ y2: CGFloat) {
            p.move(to: q(x1, y1)); p.addLine(to: q(x2, y2))
        }
        switch category {
        case .plants:
            p.move(to: q(5, 19)); p.addCurve(to: q(20, 3), control1: q(1, 8), control2: q(12, 3))
            p.addCurve(to: q(5, 19), control1: q(22, 14), control2: q(15, 23))
            line(3, 22, 18, 5)
            line(8, 16, 7, 10); line(11, 12, 11, 7); line(11, 12, 17, 13); line(8, 16, 14, 17)
        case .food:
            p.addEllipse(in: CGRect(x: q(8, 8).x, y: q(8, 8).y, width: rect.width / 3, height: rect.height * 13 / 24))
            p.addEllipse(in: CGRect(x: q(9, 3).x, y: q(9, 3).y, width: rect.width / 4, height: rect.height * 5 / 24))
            line(10, 4, 7, 1); line(14, 4, 17, 1)
            for y in [CGFloat(10), 14, 18] {
                line(8, y, 4, y - 2); line(4, y - 2, 2, y)
                line(16, y, 20, y - 2); line(20, y - 2, 22, y)
            }
        case .habitats:
            p.move(to: q(2, 20)); p.addLine(to: q(9, 7)); p.addLine(to: q(15, 17)); p.addLine(to: q(18, 12)); p.addLine(to: q(23, 20))
            line(6, 12, 9, 14); line(9, 14, 11, 11)
            p.addEllipse(in: CGRect(x: q(16, 3).x, y: q(16, 3).y, width: rect.width * 4 / 24, height: rect.height * 4 / 24))
        }
        return p
    }
}

private struct NatureFoodMark: View {
    let kind: String
    var body: some View {
        Group {
            if kind == "insect" { NatureCategoryMark(category: .food).stroke(style: FieldGuideTheme.navigationStroke) }
            else if kind == "nut" { NatureAcornMark().stroke(style: FieldGuideTheme.navigationStroke) }
            else { FineFoodMark(kind: kind).stroke(style: FieldGuideTheme.navigationStroke) }
        }.frame(width: 28, height: 28).frame(width: 64, height: 64).accessibilityHidden(true)
    }
}

private struct FineFoodMark: Shape {
    let kind: String
    func path(in rect: CGRect) -> Path {
        var p = Path()
        func q(_ x: CGFloat, _ y: CGFloat) -> CGPoint {
            CGPoint(x: rect.minX + x * rect.width / 24, y: rect.minY + y * rect.height / 24)
        }
        func line(_ a: CGPoint, _ b: CGPoint) { p.move(to: a); p.addLine(to: b) }
        func ellipse(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat) {
            p.addEllipse(in: CGRect(x: q(x,y).x, y: q(x,y).y, width: w * rect.width / 24, height: h * rect.height / 24))
        }
        switch kind {
        case "fish":
            p.move(to: q(2, 12)); p.addQuadCurve(to: q(17, 12), control: q(9, 2))
            p.addQuadCurve(to: q(2, 12), control: q(9, 22))
            p.move(to: q(17, 12)); p.addLines([q(22, 7),q(22, 17),q(17, 12)])
            ellipse(5, 10, 1, 1)
        case "mammal":
            ellipse(4, 9, 13, 9); ellipse(15, 7, 7, 7); ellipse(16, 5, 4, 4)
            line(q(21, 12),q(23, 12))
            p.move(to: q(4, 14)); p.addCurve(to: q(2, 22), control1: q(-1, 13), control2: q(0, 20))
        case "fruit":
            ellipse(3, 10, 8, 8); ellipse(11, 10, 8, 8); ellipse(7, 15, 8, 8)
            line(q(7, 10),q(12, 3)); line(q(15, 10),q(12, 3))
            p.move(to: q(12, 4)); p.addQuadCurve(to: q(21, 2), control: q(17, -1))
            p.addQuadCurve(to: q(12, 4), control: q(18, 8))
        case "seed":
            p.move(to: q(7, 20)); p.addCurve(to: q(17, 3), control1: q(0, 13), control2: q(11, 1))
            p.addCurve(to: q(7, 20), control1: q(25, 10), control2: q(14, 23))
            p.move(to: q(7, 20)); p.addQuadCurve(to: q(17, 3), control: q(16, 14))
        case "worm":
            p.move(to: q(3, 19)); p.addCurve(to: q(12, 13), control1: q(0, 9), control2: q(13, 24))
            p.addCurve(to: q(21, 5), control1: q(10, 0), control2: q(22, 17))
        case "snail":
            ellipse(5, 5, 13, 13)
            p.move(to: q(11, 9)); p.addCurve(to: q(11, 15), control1: q(17, 9), control2: q(14, 18))
            p.addCurve(to: q(11, 12), control1: q(8, 14), control2: q(9, 10))
            p.move(to: q(3, 19)); p.addLines([q(20, 19),q(22, 14),q(19, 13)])
            line(q(22, 14),q(23, 10)); line(q(19, 14),q(18, 10))
        case "water":
            p.move(to: q(12, 2)); p.addCurve(to: q(20, 15), control1: q(15, 7), control2: q(20, 10))
            p.addCurve(to: q(4, 15), control1: q(20, 25), control2: q(4, 25))
            p.addCurve(to: q(12, 2), control1: q(4, 10), control2: q(9, 7))
            line(q(8, 16),q(16, 16))
        default:
            ellipse(8, 9, 8, 10); ellipse(10, 5, 4, 4)
            for y in [CGFloat(9),12,15,18] {
                line(q(8,y),q(3,y - 2)); line(q(16,y),q(21,y - 2))
            }
        }
        return p
    }
}

private struct NatureFoodRow: View {
    let food: NatureFood
    var showsSummary = true
    var body: some View {
        HStack(spacing: 12) {
            NatureFoodArtwork(food: food)
            VStack(alignment: .leading, spacing: 6) {
                SerifText(food.name, size: 16, relativeTo: .body)
                if showsSummary { Text(food.summary).font(FieldGuideTheme.sans(12, relativeTo: .caption)) }
            }.fixedSize(horizontal: false, vertical: true).frame(maxWidth: .infinity, alignment: .leading)
        }.frame(maxWidth: .infinity, minHeight: 64, alignment: .leading).padding(.vertical, showsSummary ? 11 : 6)
    }
}

private struct NatureHabitatRow: View {
    let scene: HabitatScene
    @State private var illustration: UIImage?
    var body: some View {
        NatureHabitatLayout {
            Color.clear.overlay {
                if let illustration {
                    GeometryReader { slot in
                        Image(uiImage: illustration).resizable().scaledToFill()
                            .frame(width: slot.size.width / 0.75, height: slot.size.height, alignment: .leading)
                            .offset(y: 10)
                    }
                }
            }.clipped()
                .mask {
                    LinearGradient(stops: [.init(color: .white, location: 0),
                                               .init(color: .white.opacity(0.82), location: 0.18),
                                               .init(color: .white.opacity(0.5), location: 0.42),
                                               .init(color: .white.opacity(0.16), location: 0.72),
                                               .init(color: .clear, location: 1)],
                                       startPoint: .leading, endPoint: .trailing)
                }.accessibilityHidden(true)
            VStack(alignment: .leading, spacing: 6) {
                SerifText(scene.name, size: 16, relativeTo: .body)
                Text(scene.group).font(FieldGuideTheme.sans(12, relativeTo: .caption))
            }.fixedSize(horizontal: false, vertical: true)
        }.accessibilityElement(children: .combine)
            .task(id: scene.id) {
                illustration = nil
                let image = await HabitatArtworkCache.image(for: scene, transparentPaper: true)
                guard !Task.isCancelled else { return }
                illustration = image
            }
    }
}

// Half the 144pt session-row height; longer accessibility text grows the row.
private struct NatureHabitatLayout: Layout {
    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        guard subviews.count == 2 else { return .zero }
        let width = proposal.width ?? 320
        let text = subviews[1].sizeThatFits(ProposedViewSize(width: max(0, width - (20 + 64 + 12) - 20), height: nil))
        return CGSize(width: width, height: max(72, text.height + 16))
    }
    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        guard subviews.count == 2 else { return }
        subviews[0].place(at: CGPoint(x: bounds.minX - 10, y: bounds.minY), anchor: .topLeading,
                         proposal: ProposedViewSize(width: max(0, (bounds.width * 0.4 - 30) * 0.75), height: bounds.height))
        let textX: CGFloat = 20 + 64 + 12 // Same artwork width, gap and page inset as NatureFoodRow.
        let textWidth = max(0, bounds.width - textX - 20)
        let textHeight = subviews[1].sizeThatFits(ProposedViewSize(width: textWidth, height: nil)).height
        subviews[1].place(at: CGPoint(x: bounds.minX + textX, y: bounds.midY - textHeight / 2),
                         anchor: .topLeading,
                         proposal: ProposedViewSize(width: textWidth, height: textHeight))
    }
}

private struct NatureFoodArtwork: View {
    let food: NatureFood
    var body: some View {
        Group {
            if let image = NatureArtworkCache.foodImage(for: food) {
                Image(uiImage: image).resizable().interpolation(.high).scaledToFit().frame(width: 64, height: 64)
                    .scaleEffect(food.id == "food:molluscs" ? 0.8 : (["food:buds", "food:spiders"].contains(food.id) ? 0.85 : 1))
            } else {
                NatureFoodMark(kind: food.icon)
            }
        }.accessibilityHidden(true)
    }
}

private struct NatureElementRow: View {
    let element: NatureElement
    var subtitle: String? = nil
    @EnvironmentObject private var store: ObservationStore
    var body: some View {
        HStack(spacing: 12) {
            NatureArtwork(element: element, size: 64)
            VStack(alignment: .leading, spacing: 6) {
                SerifText(element.dutchName, size: 16, relativeTo: .body)
                Text(subtitle ?? element.scientificName).font(FieldGuideTheme.sans(12, relativeTo: .caption))
            }.fixedSize(horizontal: false, vertical: true)
                .frame(maxWidth: .infinity, alignment: .leading)
            SpeciesLogBadge(status: store.loadError != nil ? .unavailable : store.seenNatureIDs.contains(element.id) ? .logged : .notLogged,
                            speciesName: element.dutchName, diameter: 22)
                .frame(width: 44, height: 44)
                .accessibilityLabel(store.loadError != nil ? "Status onbekend" : store.seenNatureIDs.contains(element.id) ? "Gezien" : "Nog niet gezien")
        }.frame(maxWidth: .infinity, minHeight: 64, alignment: .leading)
            .padding(.vertical, 6).contentShape(Rectangle())
    }
}

enum NatureTab: String, CaseIterable {
    case overview = "Overzicht", information = "Informatie", birds = "Vogels"
}

struct NatureElementView: View {
    let element: NatureElement
    @EnvironmentObject private var store: ObservationStore
    @Environment(\.dismiss) private var dismiss
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize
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
                .anchorPreference(key: NatureHeaderBounds.self, value: .bounds) { $0 }
            Group {
                switch tab {
                case .overview:
                    Color.clear.allowsHitTesting(false)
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
        }
        .backgroundPreferenceValue(NatureHeaderBounds.self) { bounds in
            if tab == .overview {
                GeometryReader { canvas in
                    let headerHeight = bounds.map { canvas[$0].maxY } ?? 0
                    NatureArtworkPager(element: element, page: $artworkPage, topOverlap: headerHeight)
                }
            }
        }
        .background(FieldGuideTheme.ivory).foregroundStyle(FieldGuideTheme.charcoal)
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
            .background(tab == .overview ? Color.clear : FieldGuideTheme.ivory)
    }
    private var information: some View {
        VStack(alignment: .leading, spacing: 24) {
            VStack(alignment: .leading, spacing: 17) {
                VStack(alignment: .leading, spacing: 3) {
                    Text(element.scientificName).font(FieldGuideTheme.sans(22, relativeTo: .title2)).italic()
                    Text(element.category).font(FieldGuideTheme.sans(13, relativeTo: .caption))
                }
                Text(element.summary)
            }
            if let first = store.natureSeen.first(where: { $0.id == element.id }) {
                Text("Gemarkeerd op \(first.seenAt.formatted(date: .abbreviated, time: .omitted))")
                    .font(FieldGuideTheme.sans(13))
            }
            if let loadError = store.loadError { Text(loadError) }
            EqualSeasonLayout(columns: dynamicTypeSize.isAccessibilitySize ? 1 : 2) {
                ForEach(element.seasons, id: \.title) { season in
                    NatureSeasonCard(season: season)
                }
            }
            VStack(alignment: .leading, spacing: 10) {
                ForEach(Array((element.recognition + [element.confusion]).filter { !$0.isEmpty }.enumerated()), id: \.offset) { _, tip in
                    Text(tip).frame(maxWidth: .infinity, alignment: .leading)
                        .padding(14).background(FieldGuideTheme.beige, in: RoundedRectangle(cornerRadius: 12))
                }
            }
            if let distribution = element.distributionSummary {
                VStack(alignment: .leading, spacing: 8) {
                    Text("VERSPREIDING").font(FieldGuideTheme.sans(12, relativeTo: .caption))
                        .tracking(1.1).accessibilityAddTraits(.isHeader)
                    Text(distribution).frame(maxWidth: .infinity, alignment: .leading)
                }
            }
        }.font(FieldGuideTheme.sans(15))
    }
    private var birds: some View {
        let relations = element.relations.filter { relation in
            SpeciesGuideCatalog.species.contains { $0.id == relation.speciesID }
        }
        return VStack(alignment: .leading, spacing: 0) {
            ForEach(Array(relations.enumerated()), id: \.element.id) { index, relation in
                if let bird = SpeciesGuideCatalog.species.first(where: { $0.id == relation.speciesID }) {
                    NavigationLink { SpeciesDetailView(species: bird) } label: {
                        HStack(alignment: .top, spacing: 12) {
                            PrimaryBirdArtwork(species: bird).frame(width: 64, height: 64)
                            VStack(alignment: .leading, spacing: 6) {
                                HStack(alignment: .firstTextBaseline, spacing: 12) {
                                    SerifText(bird.dutchName, size: 16, relativeTo: .body)
                                        .frame(maxWidth: .infinity, alignment: .leading)
                                    Image(systemName: "chevron.right").font(.system(size: 14, weight: .light))
                                        .accessibilityHidden(true)
                                }
                                Text(relation.kind.uppercased()).font(FieldGuideTheme.sans(12, relativeTo: .caption))
                                    .tracking(1.1)
                                Text(relation.detail).font(FieldGuideTheme.sans(14))
                            }.fixedSize(horizontal: false, vertical: true)
                                .frame(maxWidth: .infinity, alignment: .leading)
                        }.padding(.vertical, 12).contentShape(Rectangle())
                    }.buttonStyle(.plain)
                    if index < relations.count - 1 { Divider() }
                }
            }
        }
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
    private var foods: [NatureFood] { NatureContextCatalog.foods(for: species.id) }
    var body: some View {
        if !plants.isEmpty || !foods.isEmpty {
            VStack(alignment: .leading, spacing: 0) {
                if !plants.isEmpty {
                    sectionTitle("HABITAT").padding(.bottom, 11)
                    ForEach(plants) { plant in
                        Divider()
                        NavigationLink { NatureElementView(element: plant) } label: {
                            NatureElementRow(element: plant, subtitle: plant.relations
                                .filter { $0.speciesID == species.id }.map(\.kind).joined(separator: " · "))
                        }.buttonStyle(.plain)
                    }
                }
                if !foods.isEmpty {
                    sectionTitle("VOEDSEL").padding(.top, 21).padding(.bottom, 11)
                    ForEach(foods) { food in
                        Divider()
                        NavigationLink {
                            NatureBirdListView(title: food.name, speciesIDs: Set(food.speciesIDs))
                        } label: { NatureFoodRow(food: food, showsSummary: false) }.buttonStyle(.plain)
                    }
                }
            }
        }
    }
    private func sectionTitle(_ title: String) -> some View {
        Text(title).font(FieldGuideTheme.sans(12, relativeTo: .caption))
            .tracking(1.1).accessibilityAddTraits(.isHeader)
    }
}

private struct NatureHeaderBounds: PreferenceKey {
    static var defaultValue: Anchor<CGRect>? { nil }
    static func reduce(value: inout Anchor<CGRect>?, nextValue: () -> Anchor<CGRect>?) {
        value = nextValue() ?? value
    }
}

private enum NatureArtworkRole: String {
    case leaf, dynamic, study
}

@MainActor
private enum NatureArtworkCache {
    private static let cache: NSCache<NSString, UIImage> = {
        let cache = NSCache<NSString, UIImage>()
        cache.totalCostLimit = 32 * 1024 * 1024
        return cache
    }()
    static func image(for element: NatureElement, role: NatureArtworkRole) -> UIImage? {
        let key = (element.id + ":" + role.rawValue) as NSString
        if let image = cache.object(forKey: key) { return image }
        let image: UIImage?
        if let regions = element.artworkRegions,
           let atlas = UIImage(named: element.atlasArtworkName)?.cgImage {
            let region: HabitatArtworkRegion
            switch role {
            case .leaf: region = regions.leaf
            case .dynamic: region = regions.dynamic
            case .study: region = regions.study
            }
            guard region.isValid else { return nil }
            let rect = CGRect(x: region.x * Double(atlas.width), y: region.y * Double(atlas.height),
                              width: region.width * Double(atlas.width), height: region.height * Double(atlas.height)).integral
            image = atlas.cropping(to: rect).map { crop in
                // Materialize the subimage before scanning alpha: a CGImage
                // crop can otherwise keep its parent's data-provider stride.
                let size = CGSize(width: crop.width, height: crop.height)
                let format = UIGraphicsImageRendererFormat()
                format.scale = 1; format.opaque = false
                let raster = UIGraphicsImageRenderer(size: size, format: format).image { _ in
                    UIImage(cgImage: crop).draw(at: .zero)
                }
                return UIImage(cgImage: trimmed(raster.cgImage ?? crop))
            }
        } else {
            let name: String
            switch role {
            case .leaf: name = element.leafArtworkName
            case .dynamic: name = element.dynamicArtworkName
            case .study: name = element.artworkName
            }
            image = UIImage(named: name)
        }
        if let image { cache.setObject(image, forKey: key, cost: Int(image.size.width * image.size.height * 4)) }
        return image
    }
    // Atlas regions are a display operation only: the source PNG stays intact.
    // Remove empty panel space so a compound leaf has the same apparent size as
    // existing leaf masters. The positive padding keeps fine tips visible.
    static func foodImage(for food: NatureFood) -> UIImage? {
        let key = (food.id + ":illustration") as NSString
        if let image = cache.object(forKey: key) { return image }
        guard let source = UIImage(named: food.artworkName)?.cgImage else { return nil }
        let region = food.artworkRegion ?? HabitatArtworkRegion(x: 0, y: 0, width: 1, height: 1)
        guard region.isValid else { return nil }
        let rect = CGRect(x: region.x * Double(source.width), y: region.y * Double(source.height),
                          width: region.width * Double(source.width), height: region.height * Double(source.height)).integral
        guard let crop = source.cropping(to: rect) else { return nil }
        let format = UIGraphicsImageRendererFormat()
        format.scale = 1; format.opaque = false; format.preferredRange = .standard
        let raster = UIGraphicsImageRenderer(size: CGSize(width: crop.width, height: crop.height), format: format).image { _ in
            UIImage(cgImage: crop).draw(at: .zero)
        }
        let image = UIImage(cgImage: trimmed(raster.cgImage ?? crop))
        cache.setObject(image, forKey: key, cost: Int(image.size.width * image.size.height * 4))
        return image
    }

    static func seasonImage(index: Int) -> UIImage? {
        let key = "season-sky-v6-\(index)" as NSString
        if let image = cache.object(forKey: key) { return image }
        guard (0..<4).contains(index), let atlas = UIImage(named: "season-sky-atlas-v6")?.cgImage else { return nil }
        let rect = CGRect(x: (index % 2) * atlas.width / 2, y: (index / 2) * atlas.height / 2,
                          width: atlas.width / 2, height: atlas.height / 2)
        guard let crop = atlas.cropping(to: rect) else { return nil }
        let image = UIImage(cgImage: crop)
        cache.setObject(image, forKey: key, cost: crop.width * crop.height * 4)
        return image
    }

    private static func trimmed(_ source: CGImage) -> CGImage {
        let width = source.width, height = source.height
        guard source.bitsPerPixel == 32, source.bitsPerComponent == 8,
              let data = source.dataProvider?.data, let bytes = CFDataGetBytePtr(data),
              CFDataGetLength(data) >= source.bytesPerRow * height else { return source }
        let alpha: Int
        switch source.alphaInfo {
        case .first, .premultipliedFirst: alpha = 0
        case .last, .premultipliedLast: alpha = 3
        default: return source
        }
        let offset = source.bitmapInfo.contains(.byteOrder32Little) ? 3 - alpha : alpha
        var left = width, right = -1, top = height, bottom = -1
        for y in 0..<height {
            for x in 0..<width where bytes[y * source.bytesPerRow + x * 4 + offset] > 8 {
                left = min(left, x); right = max(right, x)
                top = min(top, y); bottom = max(bottom, y)
            }
        }
        guard right >= left, bottom >= top else { return source }
        let rect = CGRect(x: max(0, left - 12), y: max(0, top - 12),
                          width: min(width, right + 13) - max(0, left - 12),
                          height: min(height, bottom + 13) - max(0, top - 12))
        return source.cropping(to: rect) ?? source
    }
}

private struct NatureArtworkPager: UIViewControllerRepresentable {
    let element: NatureElement
    @Binding var page: Int
    let topOverlap: CGFloat
    func makeCoordinator() -> Coordinator { Coordinator(self) }
    func makeUIViewController(context: Context) -> UIPageViewController {
        let controller = UIPageViewController(transitionStyle: .scroll, navigationOrientation: .horizontal)
        controller.view.backgroundColor = .clear
        controller.view.clipsToBounds = true
        for scroll in controller.view.subviews.compactMap({ $0 as? UIScrollView }) {
            scroll.contentInsetAdjustmentBehavior = .never
        }
        controller.delegate = context.coordinator
        context.coordinator.configure()
        controller.dataSource = context.coordinator.controllers.count > 1 ? context.coordinator : nil
        let index = min(max(0, page), context.coordinator.controllers.count - 1)
        controller.setViewControllers([context.coordinator.controllers[index]], direction: .forward, animated: false)
        return controller
    }
    func updateUIViewController(_ controller: UIPageViewController, context: Context) {
        let coordinator = context.coordinator
        coordinator.parent = self
        if coordinator.elementID != element.id {
            coordinator.configure()
            controller.dataSource = coordinator.controllers.count > 1 ? coordinator : nil
            controller.setViewControllers([coordinator.controllers[0]], direction: .forward, animated: false)
        }
        coordinator.updateOverlap(topOverlap)
        guard !coordinator.transitioning,
              let visible = controller.viewControllers?.first,
              let current = coordinator.controllers.firstIndex(where: { $0 === visible }) else { return }
        let target = min(max(0, page), coordinator.controllers.count - 1)
        if current != target {
            controller.setViewControllers([coordinator.controllers[target]], direction: target > current ? .forward : .reverse, animated: false)
        }
    }
    @MainActor
    final class Coordinator: NSObject, UIPageViewControllerDataSource, UIPageViewControllerDelegate {
        var parent: NatureArtworkPager
        var elementID = ""
        var controllers: [UIHostingController<NatureArtworkSlide>] = []
        var transitioning = false
        init(_ parent: NatureArtworkPager) { self.parent = parent }
        func configure() {
            elementID = parent.element.id
            transitioning = false
            let roles = [NatureArtworkRole.dynamic, .study].filter { NatureArtworkCache.image(for: parent.element, role: $0) != nil }
            let slides: [NatureArtworkRole] = roles.isEmpty ? [.dynamic] : roles
            controllers = slides.enumerated().map { index, role in
                let hosted = UIHostingController(rootView: NatureArtworkSlide(element: parent.element, role: role,
                    index: index, total: slides.count, topOverlap: parent.topOverlap, onAdjust: { [weak self] offset in
                        guard let self, let next = SpeciesArtworkPaging.index(after: index, offset: offset, count: self.controllers.count) else { return }
                        self.parent.page = next
                    }))
                hosted.view.backgroundColor = .clear
                hosted.safeAreaRegions = []
                return hosted
            }
        }
        func updateOverlap(_ overlap: CGFloat) {
            for controller in controllers where controller.rootView.topOverlap != overlap {
                var slide = controller.rootView
                slide.topOverlap = overlap
                controller.rootView = slide
            }
        }
        func pageViewController(_ pageViewController: UIPageViewController, viewControllerBefore viewController: UIViewController) -> UIViewController? {
            adjacent(viewController, offset: -1)
        }
        func pageViewController(_ pageViewController: UIPageViewController, viewControllerAfter viewController: UIViewController) -> UIViewController? {
            adjacent(viewController, offset: 1)
        }
        private func adjacent(_ controller: UIViewController, offset: Int) -> UIViewController? {
            guard let current = controllers.firstIndex(where: { $0 === controller }),
                  let next = SpeciesArtworkPaging.index(after: current, offset: offset, count: controllers.count) else { return nil }
            return controllers[next]
        }
        func pageViewController(_ pageViewController: UIPageViewController, willTransitionTo pendingViewControllers: [UIViewController]) {
            transitioning = true
        }
        func pageViewController(_ pageViewController: UIPageViewController, didFinishAnimating finished: Bool,
                                previousViewControllers: [UIViewController], transitionCompleted completed: Bool) {
            transitioning = false
            guard let visible = pageViewController.viewControllers?.first,
                  let index = controllers.firstIndex(where: { $0 === visible }) else { return }
            if parent.page != index { parent.page = index }
        }
    }
}

private struct NatureArtworkSlide: View {
    let element: NatureElement
    let role: NatureArtworkRole
    let index: Int
    let total: Int
    var topOverlap: CGFloat
    let onAdjust: (Int) -> Void
    var body: some View {
        GeometryReader { geometry in
            if let image = NatureArtworkCache.image(for: element, role: role) {
                let viewport = CGSize(width: geometry.size.width, height: max(0, geometry.size.height - topOverlap))
                let fitted = SpeciesArtworkLayout.size(image: image.size, viewport: viewport, horizontalBleed: false)
                let requestedRise: CGFloat = role == .dynamic ? 50 : 100
                let rise = min(requestedRise, max(0, geometry.size.height - 32 - fitted.height))
                Image(uiImage: image).resizable().interpolation(.high).scaledToFit()
                    .frame(width: fitted.width, height: fitted.height)
                    .frame(width: geometry.size.width, height: geometry.size.height, alignment: .bottom)
                    .offset(y: -32 - rise)
                    .accessibilityLabel("\(role == .dynamic ? "Volledige plant" : "Detail van bladeren, bloemen of vruchten") van \(element.dutchName), afbeelding \(index + 1) van \(total)")
                    .accessibilityHint(total > 1 ? "Veeg naar links of rechts; de afbeeldingen lopen door" : "")
                    .accessibilityAdjustableAction { direction in
                        guard total > 1 else { return }
                        if direction == .increment { onAdjust(1) }
                        else if direction == .decrement { onAdjust(-1) }
                    }
            } else {
                ArtworkPlaceholder(hero: true, accessibilityDescription: "Illustratie van \(element.dutchName) ontbreekt")
            }
        }
    }
}

private struct NatureArtwork: View {
    let element: NatureElement?
    let size: CGFloat
    var body: some View {
        Group {
            if let element, let image = NatureArtworkCache.image(for: element, role: .leaf) {
                Image(uiImage: image).resizable().interpolation(.high).scaledToFit()
            } else {
                NatureCategoryMark(category: .plants).stroke(style: FieldGuideTheme.navigationStroke).padding(18)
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
            Text("Bomen en planten").font(FieldGuideTheme.sans(20, relativeTo: .title3))
            Text("Natuurverbanden: oorspronkelijke Nederlandse samenvattingen met onderstaande plantbronnen. Botanische illustraties rechtstreeks gemaakt met de ChatGPT-beeldgenerator; geen externe foto's overgenomen.")
            Text("Voedseltypes: algemene voedingsverbanden; het dieet verschilt per seizoen, leeftijd en plaats. Wereldwijde groepen volgen EltonTraits 1.0. Een deel van de brongegevens is op genus- of familieniveau geschat. Een brede groep betekent niet dat elke vogel elk genoemd onderdeel eet. Nieuwere soortafsplitsingen en ontbrekende gegevens zijn niet automatisch ingevuld.")
            Link("Wilman et al. (2014) · EltonTraits 1.0 · CC0", destination: URL(string: "https://doi.org/10.6084/m9.figshare.3559887.v1")!).frame(minHeight: 44)
            Text("Aanvullende specifieke voedselverbanden").font(FieldGuideTheme.sans(17, relativeTo: .headline))
            ForEach(NatureContextCatalog.foodSources, id: \.url) { source in
                Link(source.title, destination: source.url).frame(minHeight: 44)
            }
            Link("BTO · Vogelkennis", destination: URL(string: "https://www.bto.org/learn")!).frame(minHeight: 44)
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

// Native rows share the logbook's family projection and the existing species renderer.
struct NatureBirdListView: View {
    let title: String
    let speciesIDs: Set<String>
    @Environment(\.dismiss) private var dismiss
    @EnvironmentObject private var store: ObservationStore
    @State private var showSearch = false
    @State private var query = ""
    @FocusState private var focused: Bool
    private var birds: [Species] { SpeciesGuideCatalog.species.filter { speciesIDs.contains($0.id) } }
    var body: some View {
        VStack(spacing: 0) {
            CenteredPageHeader(title: title) { dismiss() }
            if showSearch {
                BirdTextField("Zoek een vogel", text: $query).modifier(RoundedSearchField())
                    .autocorrectionDisabled().focused($focused).padding(20)
            }
            CatalogResultsScroll(resetKey: title + query) {
                RegionalBirdResults(birds: birds, query: query, familyGroups: true) { bird in
                    NavigationLink { SpeciesDetailView(species: bird) } label: {
                        HStack(spacing: 12) {
                            PrimaryBirdArtwork(species: bird).frame(width: 64, height: 64)
                            VStack(alignment: .leading, spacing: 6) {
                                SerifText(bird.dutchName, size: 16, relativeTo: .title3)
                                Text(bird.englishDisplayName).font(FieldGuideTheme.sans(11.2, relativeTo: .caption))
                            }.frame(maxWidth: .infinity, alignment: .leading)
                            SpeciesLogBadge(status: store.logStatus(for: bird.id), speciesName: bird.dutchName, diameter: 22)
                                .frame(width: 44, height: 44)
                        }.padding(.vertical, 6).contentShape(Rectangle())
                    }.buttonStyle(.plain)
                }.padding(.horizontal, 20).padding(.bottom, 114)
            }
        }.background(FieldGuideTheme.ivory).foregroundStyle(FieldGuideTheme.charcoal)
            .toolbar(.hidden, for: .navigationBar)
            .overlay(alignment: .topTrailing) {
                Button { showSearch.toggle() } label: {
                    Group {
                        if showSearch { Image(systemName: "xmark").font(.system(size: 22, weight: .ultraLight)) }
                        else { FineSearchMark().stroke(style: FieldGuideTheme.navigationStroke).frame(width: 22, height: 22) }
                    }.frame(width: 44, height: 44).background(FieldGuideTheme.searchControlBackground, in: Circle())
                }.buttonStyle(.plain).foregroundStyle(FieldGuideTheme.mutedIcon)
                    .padding(.trailing, 20).padding(.top, 8)
                    .accessibilityLabel(showSearch ? "Sluit zoeker" : "Zoek een vogel")
            }
            .onChange(of: showSearch) { _, shown in focused = shown; if !shown { query = "" } }
    }
}

enum NatureBirdLinks {
    static func habitatSpecies(_ sceneID: String, assignments: [SpeciesHabitatAssignment] = HabitatSceneCatalog.assignments) -> Set<String> {
        Set(assignments.filter {
            ["source-derived", "source-checked"].contains($0.reviewStatus) &&
            ($0.primarySceneID == sceneID || $0.secondarySceneIDs.contains(sceneID))
        }.map(\.speciesID))
    }
}

// Reorders matches without discarding uncertain, missing-range or wandering birds.
// A missing location keeps the ordinary complete catalog; it is never called unlikely.
struct RegionalBirdResults<Row: View>: View {
    let birds: [Species]
    let query: String
    var familyGroups = false
    var latitude: Double? = nil
    var longitude: Double? = nil
    var reportedIDs: Set<String> = []
    @ViewBuilder let row: (Species) -> Row
    @State private var location: PhotoLocationSelection?
    @State private var rangeLikely: Set<String> = []
    private var results: [Species] { SpeciesCatalogSearch.results(for: query, in: birds) }
    private var searching: Bool { !query.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }
    private var locationKey: String { "\(latitude ?? 999),\(longitude ?? 999)" }
    private var searchKey: String { "\(query):\(location?.latitude ?? 999),\(location?.longitude ?? 999)" }
    private var likelyIDs: Set<String> {
        Set(results.filter { PhotoRegionalContext.isRegular($0.id, countryCode: location?.countryCode) }.map(\.id))
            .union(rangeLikely).union(reportedIDs)
    }
    var body: some View {
        let groups = SessionSpeciesPartition.groups(results, likelyIDs: likelyIDs)
        LazyVStack(alignment: .leading, spacing: 0) {
            if results.isEmpty { Text("Geen soorten gevonden.").padding(.vertical, 20) }
            if searching && location != nil {
                if !groups.likely.isEmpty {
                    heading("WAARSCHIJNLIJK IN DEZE REGIO").padding(.top, 8)
                    rows(groups.likely)
                }
                if !groups.other.isEmpty {
                    heading("OVERIGE SOORTEN").padding(.top, groups.likely.isEmpty ? 8 : 20)
                    rows(groups.other)
                }
            } else { rows(results) }
        }
        .task(id: locationKey) {
            location = nil; rangeLikely = []
            let lat: Double, lon: Double
            if let latitude, let longitude { lat = latitude; lon = longitude }
            else if let fix = try? await SharedCurrentLocation.shared.current(policy: .browsing) {
                lat = fix.latitude; lon = fix.longitude
            } else { return }
            guard lat.isFinite, lon.isFinite, (-90...90).contains(lat), (-180...180).contains(lon), !Task.isCancelled else { return }
            let country = await Task.detached { try? CountryBoundaryIndex.bundled.get().country(latitude: lat, longitude: lon) }.value
            guard !Task.isCancelled else { return }
            location = PhotoLocationSelection(latitude: lat, longitude: lon, name: "", countryCode: country)
        }
        .task(id: searchKey) {
            rangeLikely = []
            guard searching, let location else { return }
            try? await Task.sleep(for: .milliseconds(250))
            guard !Task.isCancelled else { return }
            // Check every search match in cancellable batches. Country context
            // ranks immediately, then local range maps refine the complete list.
            let matches = results
            for start in stride(from: 0, to: matches.count, by: 64) {
                let batch = Array(matches[start..<min(start + 64, matches.count)])
                let status = await FieldRangeContext.classify(batch, at: location)
                guard !Task.isCancelled else { return }
                rangeLikely.formUnion(status.filter { $0.value == .likely }.keys)
            }
        }
    }
    private func heading(_ title: String) -> some View {
        Text(title).font(FieldGuideTheme.sans(13, relativeTo: .footnote)).tracking(1)
            .foregroundStyle(FieldGuideTheme.taupe).padding(.horizontal, 12).padding(.vertical, 4)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(FieldGuideTheme.beige.opacity(0.14), in: RoundedRectangle(cornerRadius: 8))
            .padding(.bottom, 6).accessibilityAddTraits(.isHeader)
    }
    @ViewBuilder private func rows(_ values: [Species]) -> some View {
        if familyGroups {
            let logged = values.map { LoggedSpecies(species: $0, firstObservedAt: .distantPast) }
            ForEach(LogbookProjection.families(from: logged)) { family in
                heading(family.family.dutchName.uppercased()).padding(.top, 8)
                flatRows(family.species.map(\.species))
            }
        } else { flatRows(values) }
    }
    private func flatRows(_ values: [Species]) -> some View {
        ForEach(Array(values.enumerated()), id: \.element.id) { index, bird in
            row(bird)
            if index < values.count - 1 {
                Rectangle().fill(FieldGuideTheme.charcoal.opacity(0.10)).frame(height: 0.5).accessibilityHidden(true)
            }
        }
    }
}

private struct NatureSeasonCard: View {
    let season: NatureSeason
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(season.title.uppercased()).font(FieldGuideTheme.sans(12, relativeTo: .caption))
                .tracking(1.1).accessibilityAddTraits(.isHeader)
            Text(season.detail).font(FieldGuideTheme.sans(14))
        }.frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading).padding(12)
            .background {
                GeometryReader { area in
                    if let image = NatureArtworkCache.seasonImage(index: NatureSeasonSky.index(months: season.months)) {
                        Color.clear.overlay(alignment: .topTrailing) {
                            Image(uiImage: image).resizable().scaledToFill()
                                .frame(width: area.size.width, height: area.size.height, alignment: .topTrailing)
                                .offset(x: area.size.width * 0.15, y: -area.size.height * 0.12)
                        }.clipped()
                            .mask(LinearGradient(stops: [.init(color: .clear, location: 0),
                                                       .init(color: .white.opacity(0.35), location: 0.25),
                                                       .init(color: .white, location: 0.5),
                                                       .init(color: .white, location: 1)],
                                                 startPoint: .bottomLeading, endPoint: .topTrailing))
                            .accessibilityHidden(true)
                    }
                }.background(FieldGuideTheme.beige.opacity(0.18))
            }
            .clipShape(RoundedRectangle(cornerRadius: 12))
            .overlay { RoundedRectangle(cornerRadius: 12).strokeBorder(FieldGuideTheme.taupe.opacity(0.55), lineWidth: 0.5) }
    }
}

// All cells use the tallest intrinsic text height, including wrapped seasonal titles.
private struct EqualSeasonLayout: Layout {
    var columns: Int
    private let gap: CGFloat = 5
    private func metrics(_ width: CGFloat, _ subviews: Subviews) -> (CGFloat, CGFloat, Int) {
        let count = max(1, columns)
        let cellWidth = max(0, (width - CGFloat(count - 1) * gap) / CGFloat(count))
        let height = subviews.map { $0.sizeThatFits(ProposedViewSize(width: cellWidth, height: nil)).height }.max() ?? 0
        return (cellWidth, height, count)
    }
    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        let width = proposal.width ?? 320
        let (_, height, count) = metrics(width, subviews)
        let rows = (subviews.count + count - 1) / count
        return CGSize(width: width, height: CGFloat(rows) * height + CGFloat(max(0, rows - 1)) * gap)
    }
    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        let (width, height, count) = metrics(bounds.width, subviews)
        for (index, view) in subviews.enumerated() {
            view.place(at: CGPoint(x: bounds.minX + CGFloat(index % count) * (width + gap),
                                   y: bounds.minY + CGFloat(index / count) * (height + gap)),
                       anchor: .topLeading, proposal: ProposedViewSize(width: width, height: height))
        }
    }
}

enum NatureSeasonSky {
    static func index(months: [Int]) -> Int {
        let sets = [Set([3, 4, 5]), Set([6, 7, 8]), Set([9, 10, 11]), Set([12, 1, 2])]
        // Ties prefer the first season in the supplied period (e.g. autumn/winter).
        let first = months.first.flatMap { month in sets.firstIndex { $0.contains(month) } } ?? 0
        return (0..<4).max { left, right in
            let a = Set(months).intersection(sets[left]).count
            let b = Set(months).intersection(sets[right]).count
            return a == b ? (left != first && right == first) : a < b
        } ?? 0
    }
}
