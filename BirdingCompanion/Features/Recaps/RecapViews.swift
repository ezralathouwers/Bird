import SwiftUI
import Charts
import UIKit

struct RecapHistoryMark: Shape {
    func path(in rect: CGRect) -> Path {
        var p = Path()
        let side = min(rect.width, rect.height)
        let center = CGPoint(x: rect.midX, y: rect.midY)
        // A single open circular stroke, with an outlined arrowhead at its upper-left end.
        p.addArc(center: center, radius: side * 0.36, startAngle: .degrees(180), endAngle: .degrees(-90), clockwise: true)
        p.move(to: CGPoint(x: rect.midX, y: rect.midY - side * 0.36))
        p.addLine(to: CGPoint(x: rect.midX - side * 0.21, y: rect.midY - side * 0.36))
        p.move(to: CGPoint(x: rect.midX - side * 0.07, y: rect.midY - side * 0.50))
        p.addLine(to: CGPoint(x: rect.midX - side * 0.21, y: rect.midY - side * 0.36))
        p.addLine(to: CGPoint(x: rect.midX - side * 0.07, y: rect.midY - side * 0.22))
        return p
    }
}

struct RecapArchiveView: View {
    @EnvironmentObject private var store: ObservationStore
    @Environment(\.dismiss) private var dismiss
    @State private var now = Date()
    private var periods: [RecapPeriod] {
        RecapProjection.archive(observations: store.observations, sessions: store.sessions, plants: store.natureSeen, now: now,
            remembered: Set(UserDefaults.standard.stringArray(forKey: RecapDelivery.preferenceKey) ?? []))
    }
    private var years: [Int] { Array(Set(periods.map(\.year))).sorted(by: >) }
    var body: some View {
        VStack(spacing: 0) {
            CenteredPageHeader(title: "Overzichten") { dismiss() }
            CatalogResultsScroll(resetKey: "recap-archive") {
                LazyVStack(alignment: .leading, spacing: 24) {
                    Text("Jouw tijd buiten, in vogelvlucht.")
                        .font(FieldGuideTheme.sans(24, relativeTo: .title2)).padding(.top, 16)
                    Text("Blik terug op je maanden en jaren. Overzichten volgen je logboek en worden bijgewerkt als je waarnemingen aanpast.")
                        .font(FieldGuideTheme.sans(15)).foregroundStyle(FieldGuideTheme.taupe)
                    if let error = store.loadError { Text(error) }
                    else {
                        ForEach(years, id: \.self) { year in
                            VStack(alignment: .leading, spacing: 0) {
                                RecapSectionTitle(text: "\(year)").padding(.bottom, 12)
                                ForEach(periods.filter { $0.year == year }) { period in
                                    NavigationLink { BirdingRecapView(period: period) } label: {
                                        HStack(spacing: 14) {
                                            RecapHistoryMark().stroke(style: FieldGuideTheme.navigationStroke)
                                                .frame(width: 26, height: 26).padding(10)
                                                .background(FieldGuideTheme.searchControlBackground, in: Circle())
                                            VStack(alignment: .leading, spacing: 4) {
                                                Text(period.isYear ? "Jaaroverzicht \(period.year)" : period.title)
                                                    .font(FieldGuideTheme.sans(20, relativeTo: .headline))
                                                Text(isOngoing(period) ? "Tot nu toe" : period.isYear ? "Een heel jaar buiten" : "Maandoverzicht")
                                                    .font(FieldGuideTheme.sans(13, relativeTo: .caption))
                                                    .foregroundStyle(FieldGuideTheme.taupe)
                                            }.frame(maxWidth: .infinity, alignment: .leading)
                                            FineControlIcon(symbol: "chevron.right").frame(width: 22, height: 22)
                                        }.padding(.vertical, 16).contentShape(Rectangle())
                                    }.buttonStyle(.plain)
                                    Divider()
                                }
                            }
                        }
                    }
                }.padding(.horizontal, 20).padding(.bottom, 114)
            }
        }.foregroundStyle(FieldGuideTheme.charcoal).background(FieldGuideTheme.ivory)
            .toolbar(.hidden, for: .navigationBar).onAppear { now = Date() }
    }
    private func isOngoing(_ period: RecapPeriod) -> Bool {
        period.interval(calendar: RecapProjection.calendar).map { now < $0.end } ?? false
    }
}

struct BirdingRecapView: View {
    let period: RecapPeriod
    var offeredAutomatically = false
    @EnvironmentObject private var store: ObservationStore
    @Environment(\.dismiss) private var dismiss
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize
    @State private var report: BirdingRecap?
    @State private var showMap = false
    @State private var now = Date()
    var body: some View {
        VStack(spacing: 0) {
            CenteredPageHeader(title: period.isYear ? "Jaaroverzicht" : "Maandoverzicht") { dismiss() }
            CatalogResultsScroll(resetKey: period.id) {
                if let error = store.loadError { Text(error).padding(20) }
                else if let report {
                    VStack(alignment: .leading, spacing: 30) {
                        introduction(report)
                        totals(report)
                        if !period.isYear, !report.species.isEmpty {
                            NavigationLink { RecapBirdListView(title: "Vogels van " + period.title.lowercased(), ids: report.species.map(\.id)) } label: {
                                Text("Bekijk alle \(report.species.count) vogelsoorten").font(FieldGuideTheme.sans(15)).frame(minHeight: 44)
                            }
                        }
                        if report.hasActivity {
                            discoveries(report)
                            rhythm(report)
                            highlights(report)
                            places(report)
                            plants(report)
                            goals(report)
                            natureConnection(report)
                            if period.isYear { gallery(report) }
                        } else {
                            Text("Nog geen waarnemingen, sessies of als gezien gemarkeerde planten in deze periode. Je overzicht vult zich vanzelf met je logboek.")
                                .font(FieldGuideTheme.sans(17)).padding(.vertical, 12)
                        }
                        footer(report)
                    }.padding(.horizontal, 20).padding(.top, 16).padding(.bottom, 114)
                } else { ProgressView("Je overzicht samenstellen…").padding(30) }
            }
        }.background(FieldGuideTheme.ivory).foregroundStyle(FieldGuideTheme.charcoal)
            .toolbar(.hidden, for: .navigationBar)
            .task(id: store.revision) { refresh() }
            .fullScreenCover(isPresented: $showMap) {
                FirstObservationsMapView(observations: report?.observations ?? [], mapTitle: period.title)
            }
    }
    private func refresh() {
        now = Date()
        guard store.loadError == nil else { report = nil; return }
        report = RecapProjection.report(period, observations: store.observations, sessions: store.sessions,
            plants: store.natureSeen, goals: store.goals, now: now)
        if report?.ongoing == false {
            var delivered = Set(UserDefaults.standard.stringArray(forKey: RecapDelivery.preferenceKey) ?? [])
            delivered.formUnion(RecapDelivery.receipts(for: period))
            UserDefaults.standard.set(delivered.sorted(), forKey: RecapDelivery.preferenceKey)
        }
    }
    private func introduction(_ report: BirdingRecap) -> some View {
        VStack(alignment: .leading, spacing: 10) {
            Text(period.title).font(FieldGuideTheme.sans(36, relativeTo: .largeTitle)).accessibilityAddTraits(.isHeader)
            if report.ongoing {
                Text("TOT NU TOE · \(shortDate(report.generatedAt))")
                    .font(FieldGuideTheme.sans(11, relativeTo: .caption)).tracking(1.3)
            }
            Text(report.hasActivity ? "\(report.species.count) vogelsoorten, \(report.activeDays) dagen met waarnemingen. Dit \(report.ongoing ? "is" : "was") jouw \(period.isYear ? "jaar" : "maand") buiten."
                 : "Een plek voor jouw ontdekkingen.")
                .font(FieldGuideTheme.sans(18)).fixedSize(horizontal: false, vertical: true)
            if offeredAutomatically {
                Text("Je vindt dit overzicht later terug via de terugblikknop op Ontdek.")
                    .font(FieldGuideTheme.sans(13)).foregroundStyle(FieldGuideTheme.taupe)
            }
        }
    }
    private func totals(_ report: BirdingRecap) -> some View {
        LazyVGrid(columns: Array(repeating: GridItem(.flexible()), count: dynamicTypeSize.isAccessibilitySize ? 1 : 2), spacing: 8) {
            metric("\(report.observations.count)", "waarnemingen")
            metric("\(report.species.count)", "vogelsoorten")
            metric("\(report.sessions.count)", "sessies")
            metric(duration(report.duration), "sessietijd")
            metric("\(report.newSpecies.count)", "nieuwe soorten")
            metric("\(report.activeDays)", "actieve vogeldagen")
        }
    }
    private func metric(_ value: String, _ label: String) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(value).font(FieldGuideTheme.sans(30, relativeTo: .title))
            Text(label).font(FieldGuideTheme.sans(13, relativeTo: .caption)).foregroundStyle(FieldGuideTheme.taupe)
        }.frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading).padding(16)
            .background(FieldGuideTheme.searchControlBackground, in: RoundedRectangle(cornerRadius: 16))
            .accessibilityElement(children: .combine)
    }
    @ViewBuilder private func discoveries(_ report: BirdingRecap) -> some View {
        if !report.newSpecies.isEmpty {
            VStack(alignment: .leading, spacing: 12) {
                RecapSectionTitle(text: "Voor het eerst in je logboek")
                ForEach(Array(report.newSpecies.prefix(6)), id: \.self) { id in
                    birdRow(id, subtitle: report.species.first { $0.id == id }.map { shortDate($0.firstDate) } ?? "")
                }
                if report.newSpecies.count > 6 {
                    NavigationLink { RecapBirdListView(title: "Nieuwe soorten", ids: report.newSpecies) } label: {
                        Text("Bekijk alle \(report.newSpecies.count) nieuwe soorten").frame(minHeight: 44)
                    }
                }
            }
        }
        if let returning = report.returning {
            VStack(alignment: .leading, spacing: 12) {
                RecapSectionTitle(text: "Weer in je logboek")
                birdRow(returning.speciesID, subtitle: "Na \(returning.days) dagen zonder opgeslagen waarneming · \(shortDate(returning.date))")
            }
        }
    }
    private func rhythm(_ report: BirdingRecap) -> some View {
        VStack(alignment: .leading, spacing: 14) {
            RecapSectionTitle(text: period.isYear ? "Je jaar in maanden" : "Je maand in dagen")
            Text("Vogelsoorten per \(period.isYear ? "maand" : "dag")").font(FieldGuideTheme.sans(14))
            Chart(report.bins) { bin in
                BarMark(x: .value("Periode", bin.date, unit: period.isYear ? .month : .day), y: .value("Vogelsoorten", bin.species))
                    .foregroundStyle(FieldGuideTheme.khaki).cornerRadius(3)
            }.chartXAxis {
                AxisMarks(values: .stride(by: period.isYear ? .month : .day, count: period.isYear ? 2 : 7)) {
                    AxisValueLabel(format: period.isYear ? .dateTime.month(.abbreviated) : .dateTime.day())
                }
            }.chartYAxis { AxisMarks(values: .automatic(desiredCount: 3)) }
                .frame(height: 160)
                .accessibilityLabel(period.isYear ? "Aantal vogelsoorten per maand" : "Aantal vogelsoorten per dag")
            if period.isYear {
                Text("Verschillende soorten sinds 1 januari").font(FieldGuideTheme.sans(14))
                Chart(report.bins) { bin in
                    LineMark(x: .value("Maand", bin.date, unit: .month), y: .value("Verschillende soorten", bin.cumulativeSpecies))
                        .foregroundStyle(FieldGuideTheme.khaki)
                    PointMark(x: .value("Maand", bin.date, unit: .month), y: .value("Verschillende soorten", bin.cumulativeSpecies))
                        .foregroundStyle(FieldGuideTheme.khaki).symbolSize(16)
                }.chartXAxis { AxisMarks(values: .stride(by: .month, count: 2)) { AxisValueLabel(format: .dateTime.month(.abbreviated)) } }
                    .chartYAxis { AxisMarks(values: .automatic(desiredCount: 3)) }.frame(height: 140)
                    .accessibilityLabel("Opbouw van je jaarlijst")
                ForEach(report.bins) { bin in
                    HStack {
                        Text(RecapPeriod.monthNames[bin.id - 1])
                        Spacer()
                        Text("\(bin.species) soorten · \(bin.observations) waarnemingen")
                    }.font(FieldGuideTheme.sans(13)).accessibilityElement(children: .combine)
                }
            }
            if let previous = report.previousSpecies, let observations = report.previousObservations {
                Text("Ter vergelijking: je vorige \(period.isYear ? "jaar" : "maand") bevat \(previous) vogelsoorten en \(observations) waarnemingen. Verschillen kunnen ook komen door hoe vaak je op pad ging of wat je hebt ingevoerd.")
                    .font(FieldGuideTheme.sans(13)).foregroundStyle(FieldGuideTheme.taupe)
            }
        }
    }
    @ViewBuilder private func highlights(_ report: BirdingRecap) -> some View {
        if !report.species.isEmpty || !report.sessions.isEmpty {
            VStack(alignment: .leading, spacing: 14) {
                RecapSectionTitle(text: "Om te onthouden")
                if let bird = report.species.max(by: { a, b in a.sessions == b.sessions ? a.observations < b.observations : a.sessions < b.sessions }) {
                    birdRow(bird.id, subtitle: bird.sessions > 0 ? "In \(bird.sessions) sessies · \(bird.observations) waarnemingen" : "\(bird.observations) waarnemingen")
                }
                if let session = report.sessions.first {
                    RecapNote(title: "Soortenrijkste sessie", text: "\(safeName(session.session.locationName)) · \(shortDate(session.session.startedAt))\n\(session.species) soorten binnen deze periode")
                }
                if let memory = report.observations.last(where: { !$0.notes.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }) {
                    RecapNote(title: "Uit je veldboek · \(SessionStats.bird(memory.speciesID).dutchName) · \(shortDate(memory.observedAt))", text: memory.notes)
                }
                if let busiest = report.bins.max(by: { $0.observations < $1.observations }), busiest.observations > 0 {
                    RecapNote(title: period.isYear ? "Drukste vogelmaand" : "Dag met de meeste waarnemingen",
                              text: "\(period.isYear ? RecapPeriod.monthNames[busiest.id - 1] : shortDate(busiest.date)) · \(busiest.observations) waarnemingen")
                }
            }
        }
    }
    @ViewBuilder private func places(_ report: BirdingRecap) -> some View {
        if !report.places.isEmpty {
            VStack(alignment: .leading, spacing: 14) {
                HStack {
                    RecapSectionTitle(text: "Jouw plekken")
                    Spacer()
                    Button { showMap = true } label: {
                        FineControlIcon(symbol: "map").frame(width: 44, height: 44)
                            .background(FieldGuideTheme.searchControlBackground, in: Circle())
                    }.buttonStyle(.plain).accessibilityLabel("Bekijk alle waarnemingen van \(period.title) op de kaart")
                }
                ForEach(Array(report.places.prefix(period.isYear ? 10 : 5))) { place in
                    HStack(alignment: .top, spacing: 12) {
                        VStack(alignment: .leading, spacing: 4) {
                            Text(place.name).font(FieldGuideTheme.sans(18, relativeTo: .headline))
                            Text("\(place.species) soorten · \(place.observations) waarnemingen").font(FieldGuideTheme.sans(13))
                        }.frame(maxWidth: .infinity, alignment: .leading)
                        if let code = place.countryCode { CountryFlagBadge(code: code, diameter: 22) }
                    }.padding(.vertical, 4)
                }
                if report.places.count > (period.isYear ? 10 : 5) {
                    Text("En \(report.places.count - (period.isYear ? 10 : 5)) andere plekken op je kaart.").font(FieldGuideTheme.sans(13))
                }
                if period.isYear, !report.countries.isEmpty {
                    RecapSectionTitle(text: "Landen").padding(.top, 8)
                    ForEach(report.countries) { country in
                        HStack {
                            if let code = country.countryCode { CountryFlagBadge(code: code, diameter: 22) }
                            Text(country.name)
                            Spacer()
                            Text("\(country.species) soorten")
                        }.font(FieldGuideTheme.sans(15))
                    }
                }
            }
        }
    }
    @ViewBuilder private func plants(_ report: BirdingRecap) -> some View {
        if !report.plants.isEmpty {
            VStack(alignment: .leading, spacing: 12) {
                RecapSectionTitle(text: "Ook ontdekt")
                Text("\(report.plants.count) bomen of planten als gezien gemarkeerd.").font(FieldGuideTheme.sans(17))
                ForEach(report.plants) { record in
                    if let plant = NatureCatalog.elements.first(where: { $0.id == record.id }) {
                        NavigationLink { NatureElementView(element: plant) } label: {
                            HStack {
                                Text(plant.dutchName).font(FieldGuideTheme.sans(18))
                                Spacer()
                                Text(shortDate(record.seenAt)).font(FieldGuideTheme.sans(13))
                            }.frame(minHeight: 44).contentShape(Rectangle())
                        }.buttonStyle(.plain)
                    }
                }
            }
        }
    }
    @ViewBuilder private func goals(_ report: BirdingRecap) -> some View {
        if !report.goals.isEmpty {
            VStack(alignment: .leading, spacing: 14) {
                RecapSectionTitle(text: "Dichter bij je doel")
                ForEach(report.goals) { row in
                    VStack(alignment: .leading, spacing: 8) {
                        Text(row.goal.name).font(FieldGuideTheme.sans(19, relativeTo: .headline))
                        Text("+\(row.gained) soorten · \(row.after) van \(row.goal.speciesIDs.count)\(row.completed ? " · Volledig afgevinkt" : "")")
                            .font(FieldGuideTheme.sans(13))
                        ProgressView(value: Double(row.after), total: Double(max(1, row.goal.speciesIDs.count))).tint(FieldGuideTheme.khaki)
                    }.padding(16).background(FieldGuideTheme.searchControlBackground, in: RoundedRectangle(cornerRadius: 14))
                }
                Text("Berekend met de soortenlijsten van je huidige doelstellingen en je logboek tot het einde van deze periode.")
                    .font(FieldGuideTheme.sans(12)).foregroundStyle(FieldGuideTheme.taupe)
            }
        }
    }
    @ViewBuilder private func natureConnection(_ report: BirdingRecap) -> some View {
        if let bird = report.species.first(where: { !NatureCatalog.forBird($0.id).isEmpty }),
           let plant = NatureCatalog.forBird(bird.id).first,
           let relation = plant.relations.first(where: { $0.speciesID == bird.id }) {
            VStack(alignment: .leading, spacing: 12) {
                RecapSectionTitle(text: "Een verband om te ontdekken")
                birdRow(bird.id, subtitle: "\(plant.dutchName) · \(relation.kind)")
                Text(relation.detail).font(FieldGuideTheme.sans(15))
                NavigationLink { NatureElementView(element: plant) } label: {
                    Text("Meer over \(plant.dutchName.lowercased())").frame(minHeight: 44)
                }
                Text("Uit de natuurgids, bij een vogel uit dit overzicht. Dit is geen vastgelegde interactie tijdens je waarneming.")
                    .font(FieldGuideTheme.sans(12)).foregroundStyle(FieldGuideTheme.taupe)
            }
        }
    }
    private func gallery(_ report: BirdingRecap) -> some View {
        VStack(alignment: .leading, spacing: 14) {
            RecapSectionTitle(text: "Jouw vogels van \(period.year)")
            LazyVGrid(columns: [GridItem(.adaptive(minimum: 88))], spacing: 16) {
                ForEach(Array(report.species.prefix(12))) { bird in
                    let species = SessionStats.bird(bird.id)
                    NavigationLink { SpeciesDetailView(species: species) } label: {
                        VStack(spacing: 6) {
                            PrimaryBirdArtwork(species: species).frame(height: 78).accessibilityHidden(true)
                            Text(species.dutchName).font(FieldGuideTheme.sans(12, relativeTo: .caption)).multilineTextAlignment(.center)
                        }.frame(maxWidth: .infinity, minHeight: 108, alignment: .top)
                    }.buttonStyle(.plain)
                }
            }
            NavigationLink { RecapBirdListView(title: "Vogels van \(period.year)", ids: report.species.map(\.id)) } label: {
                Text("Bekijk alle \(report.species.count) soorten").frame(minHeight: 44)
            }
        }
    }
    private func footer(_ report: BirdingRecap) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            ShareLink(item: "Mijn Birder-\(period.isYear ? "jaar" : "maand")overzicht · \(period.title)\(report.ongoing ? " · tot nu toe" : "")\n\(report.observations.count) waarnemingen · \(report.species.count) vogelsoorten · \(report.newSpecies.count) nieuwe soorten\n\(report.sessions.count) sessies · \(duration(report.duration)) sessietijd") {
                Label("Deel je kerncijfers", systemImage: "square.and.arrow.up").font(FieldGuideTheme.sans(15)).frame(minHeight: 44)
            }
            Text("Gebaseerd op bevestigde waarnemingen van wilde vogels. Sessietijd telt alleen afgeronde sessies; overlappende tijd telt één keer. Een nieuwe soort is nieuw voor je opgeslagen logboek. Het aantal waarnemingen telt logboekregels, niet individuele vogels. Ontbrekende gegevens worden niet aangevuld.")
                .font(FieldGuideTheme.sans(12)).foregroundStyle(FieldGuideTheme.taupe)
        }
    }
    private func birdRow(_ id: String, subtitle: String) -> some View {
        let species = SessionStats.bird(id)
        return NavigationLink { SpeciesDetailView(species: species) } label: {
            HStack(spacing: 14) {
                PrimaryBirdArtwork(species: species).frame(width: 72, height: 72).accessibilityHidden(true)
                VStack(alignment: .leading, spacing: 5) {
                    SerifText(species.dutchName, size: 20, relativeTo: .headline)
                    Text(subtitle).font(FieldGuideTheme.sans(13)).foregroundStyle(FieldGuideTheme.taupe)
                }.frame(maxWidth: .infinity, alignment: .leading)
            }.contentShape(Rectangle()).padding(.vertical, 3)
        }.buttonStyle(.plain)
    }
    private func shortDate(_ date: Date) -> String {
        date.formatted(.dateTime.locale(Locale(identifier: "nl_BE")).day().month(.abbreviated))
    }
    private func duration(_ time: TimeInterval) -> String {
        let minutes = Int(time / 60)
        return minutes >= 60 ? "\(minutes / 60)u \(minutes % 60)min" : "\(minutes)min"
    }
    private func safeName(_ name: String) -> String {
        name.isEmpty || RecapProjection.looksLikeCoordinates(name) ? "Naamloze plek" : name
    }
}

private struct RecapSectionTitle: View {
    let text: String
    var body: some View {
        Text(text.uppercased()).font(FieldGuideTheme.sans(12, relativeTo: .caption)).tracking(1.6)
            .accessibilityAddTraits(.isHeader).fixedSize(horizontal: false, vertical: true)
    }
}
private struct RecapNote: View {
    let title: String
    let text: String
    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(title).font(FieldGuideTheme.sans(14)).foregroundStyle(FieldGuideTheme.taupe)
            Text(text).font(FieldGuideTheme.sans(18))
        }.frame(maxWidth: .infinity, alignment: .leading).padding(16)
            .background(FieldGuideTheme.searchControlBackground, in: RoundedRectangle(cornerRadius: 14))
    }
}
private struct RecapBirdListView: View {
    let title: String
    let ids: [String]
    @Environment(\.dismiss) private var dismiss
    var body: some View {
        VStack(spacing: 0) {
            CenteredPageHeader(title: title) { dismiss() }
            CatalogResultsScroll(resetKey: title) {
                LazyVStack(spacing: 0) {
                    ForEach(ids.map { SessionStats.bird($0) }.sorted { $0.dutchName.localizedStandardCompare($1.dutchName) == .orderedAscending }) { bird in
                        NavigationLink { SpeciesDetailView(species: bird) } label: {
                            HStack(spacing: 14) {
                                PrimaryBirdArtwork(species: bird).frame(width: 72, height: 72).accessibilityHidden(true)
                                SerifText(bird.dutchName, size: 22, relativeTo: .headline).frame(maxWidth: .infinity, alignment: .leading)
                            }.padding(.vertical, 10).contentShape(Rectangle())
                        }.buttonStyle(.plain)
                        Divider()
                    }
                }.padding(.horizontal, 20).padding(.bottom, 114)
            }
        }.background(FieldGuideTheme.ivory).foregroundStyle(FieldGuideTheme.charcoal).toolbar(.hidden, for: .navigationBar)
    }
}

/// Offer only on an unobstructed foreground home screen. Never interrupt recording,
/// logging, permission dialogs, celebrations or another presented native screen.
struct AutomaticRecapPresentation: ViewModifier {
    let isAvailable: Bool
    @EnvironmentObject private var store: ObservationStore
    @Environment(\.scenePhase) private var scenePhase
    @State private var offered: RecapPeriod?
    private var ready: Bool { isAvailable && scenePhase == .active && store.loadError == nil }
    private struct Attempt: Equatable { let ready: Bool; let revision: UUID }
    func body(content: Content) -> some View {
        content
            .task(id: Attempt(ready: ready, revision: store.revision)) {
                guard ready else { return }
                // Wait for launch and any native sheet/permission presentation to settle.
                while !Task.isCancelled {
                    do { try await Task.sleep(for: .seconds(1)) } catch { return }
                    guard ready, offered == nil else { return }
                    guard UIApplication.shared.applicationState == .active else { continue }
                    let hasPresentation = UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }
                        .flatMap(\.windows).filter(\.isKeyWindow).contains { $0.rootViewController?.presentedViewController != nil }
                    guard !hasPresentation else { continue }
                    let delivered = Set(UserDefaults.standard.stringArray(forKey: RecapDelivery.preferenceKey) ?? [])
                    offered = RecapDelivery.candidate(now: Date(), delivered: delivered, observations: store.observations,
                        sessions: store.sessions, plants: store.natureSeen)
                    return
                }
            }
            .fullScreenCover(item: $offered) { period in
                AutomaticRecapFlow(period: period)
            }
    }
}

// A presented recap owns its observation navigation so a bird's history can open
// another map without asking the already-presenting application root to do so.
private struct AutomaticRecapFlow: View {
    let period: RecapPeriod
    @StateObject private var observationNavigation = ObservationNavigation()
    var body: some View {
        NavigationStack { BirdingRecapView(period: period, offeredAutomatically: true) }
            .environmentObject(observationNavigation)
            .fullScreenCover(item: $observationNavigation.selection) { observation in
                ObservationMapView(observation: observation, species: observationNavigation.species ?? SessionStats.bird(observation.speciesID))
            }
    }
}
