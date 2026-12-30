import Foundation

/// Calendar periods are local to the device; all comparisons are half-open [start, end).
struct RecapPeriod: Hashable, Codable, Identifiable, Sendable {
    let year: Int
    var month: Int? = nil
    var id: String { month.map { String(format: "month-%04d-%02d", year, $0) } ?? "year-\(year)" }
    var isYear: Bool { month == nil }
    var title: String {
        guard let month, (1...12).contains(month) else { return "\(year)" }
        return "\(Self.monthNames[month - 1]) \(year)"
    }
    init(year: Int, month: Int? = nil) { self.year = year; self.month = month }
    init?(deliveryID: String) {
        let parts = deliveryID.split(separator: "-", omittingEmptySubsequences: false)
        guard parts.count == 2 || parts.count == 3, let year = Int(parts[1]), (1...9998).contains(year) else { return nil }
        if parts[0] == "year", parts.count == 2 { self.init(year: year) }
        else if parts[0] == "month", parts.count == 3, let month = Int(parts[2]), (1...12).contains(month) { self.init(year: year, month: month) }
        else { return nil }
    }
    static let monthNames = ["Januari", "Februari", "Maart", "April", "Mei", "Juni", "Juli", "Augustus", "September", "Oktober", "November", "December"]
    func interval(calendar: Calendar) -> DateInterval? {
        guard (1...9998).contains(year), month.map({ (1...12).contains($0) }) ?? true,
              let start = calendar.date(from: DateComponents(year: year, month: month ?? 1, day: 1)),
              let end = calendar.date(byAdding: isYear ? .year : .month, value: 1, to: start) else { return nil }
        return DateInterval(start: start, end: end)
    }
    func previous(calendar: Calendar) -> RecapPeriod? {
        guard let interval = interval(calendar: calendar),
              let date = calendar.date(byAdding: isYear ? .year : .month, value: -1, to: interval.start) else { return nil }
        return RecapPeriod(year: calendar.component(.year, from: date), month: isYear ? nil : calendar.component(.month, from: date))
    }
}

struct RecapSpecies: Identifiable, Sendable {
    let id: String
    let observations: Int
    let sessions: Int
    let firstDate: Date
}
struct RecapReturn: Sendable { let speciesID: String; let days: Int; let date: Date }
struct RecapBin: Identifiable, Sendable {
    let id: Int
    let date: Date
    let observations: Int
    let species: Int
    let cumulativeSpecies: Int
}
struct RecapSession: Identifiable, Sendable {
    let session: BirdSession
    let species: Int
    let observations: Int
    var id: UUID { session.id }
}
struct RecapPlace: Identifiable, Sendable {
    let id: String
    let name: String
    let countryCode: String?
    let observations: Int
    let species: Int
}
struct RecapGoal: Identifiable, Sendable {
    let goal: BirdGoal
    let before: Int
    let after: Int
    var id: UUID { goal.id }
    var gained: Int { after - before }
    var completed: Bool { after == goal.speciesIDs.count && before < after }
}
struct BirdingRecap: Sendable {
    let period: RecapPeriod
    let generatedAt: Date
    let ongoing: Bool
    let observations: [Observation]
    let species: [RecapSpecies]
    let newSpecies: [String]
    let returning: RecapReturn?
    let sessions: [RecapSession]
    let duration: TimeInterval
    let activeDays: Int
    let places: [RecapPlace]
    let countries: [RecapPlace]
    let bins: [RecapBin]
    let plants: [NatureSeenRecord]
    let goals: [RecapGoal]
    let previousObservations: Int?
    let previousSpecies: Int?
    var hasActivity: Bool { !observations.isEmpty || !sessions.isEmpty || !plants.isEmpty }
    var speciesIDs: Set<String> { Set(species.map(\.id)) }
}

enum RecapProjection {
    static var calendar: Calendar {
        var result = Calendar(identifier: .gregorian)
        result.locale = Locale(identifier: "nl_BE")
        result.timeZone = .current
        return result
    }
    static func eligible(_ observation: Observation) -> Bool {
        observation.status == .confirmed && !observation.isCaptive && observation.observedAt.timeIntervalSince1970.isFinite
    }
    static func archive(observations: [Observation], sessions: [BirdSession], plants: [NatureSeenRecord],
                        now: Date, calendar: Calendar = RecapProjection.calendar, remembered: Set<String> = []) -> [RecapPeriod] {
        // Explicitly requested previews remain available even before their closing date.
        var result: Set<RecapPeriod> = [.init(year: 2026, month: 12), .init(year: 2026)]
        for key in remembered {
            if let period = RecapPeriod(deliveryID: key), let interval = period.interval(calendar: calendar), interval.start <= now {
                result.insert(period)
            }
        }
        let dates = observations.filter(eligible).map(\.observedAt) + sessions.map(\.startedAt) + plants.map(\.seenAt)
        for date in dates where date <= now && date.timeIntervalSince1970.isFinite {
            let year = calendar.component(.year, from: date)
            guard (1...9998).contains(year) else { continue }
            result.insert(.init(year: year)); result.insert(.init(year: year, month: calendar.component(.month, from: date)))
        }
        // The latest completed period is also discoverable when it had no activity.
        if let latest = latestCompleted(now: now, calendar: calendar) { result.insert(latest) }
        return result.sorted {
            if $0.year != $1.year { return $0.year > $1.year }
            return ($0.month ?? 13) > ($1.month ?? 13)
        }
    }
    static func latestCompleted(now: Date, calendar: Calendar = RecapProjection.calendar) -> RecapPeriod? {
        let year = calendar.component(.year, from: now), month = calendar.component(.month, from: now)
        if month == 1 { return .init(year: year - 1) }
        return .init(year: year, month: month - 1)
    }
    static func report(_ period: RecapPeriod, observations: [Observation], sessions: [BirdSession],
                       plants: [NatureSeenRecord], goals: [BirdGoal], now: Date,
                       calendar: Calendar = RecapProjection.calendar) -> BirdingRecap {
        // All callers create valid periods, including decoded delivery keys being ignored unless valid.
        guard let interval = period.interval(calendar: calendar) else { preconditionFailure("Invalid recap period") }
        let cutoff = min(now, interval.end)
        func inside(_ date: Date) -> Bool { date >= interval.start && date < interval.end && date <= now }
        var seen = Set<UUID>()
        let history = observations.filter { eligible($0) && $0.observedAt <= now && $0.observedAt < interval.end }
            .sorted { $0.observedAt == $1.observedAt ? $0.id.uuidString < $1.id.uuidString : $0.observedAt < $1.observedAt }
            .filter { seen.insert($0.id).inserted }
        let logs = history.filter { inside($0.observedAt) }
        let grouped = Dictionary(grouping: logs, by: \.speciesID)
        let birds = grouped.map { id, entries in
            RecapSpecies(id: id, observations: entries.count, sessions: Set(entries.compactMap(\.sessionID)).count,
                         firstDate: entries[0].observedAt)
        }.sorted { $0.observations == $1.observations ? $0.id < $1.id : $0.observations > $1.observations }
        let before = history.filter { $0.observedAt < interval.start }
        let previousIDs = Set(before.map(\.speciesID))
        let new = birds.filter { !previousIDs.contains($0.id) }.sorted {
            $0.firstDate == $1.firstDate ? $0.id < $1.id : $0.firstDate < $1.firstDate
        }.map(\.id)
        let lastBefore = Dictionary(grouping: before, by: \.speciesID).compactMapValues { $0.last?.observedAt }
        let returning = birds.compactMap { bird -> RecapReturn? in
            guard let prior = lastBefore[bird.id], let days = calendar.dateComponents([.day], from: prior, to: bird.firstDate).day,
                  days >= 180 else { return nil }
            return RecapReturn(speciesID: bird.id, days: days, date: bird.firstDate)
        }.sorted { $0.days == $1.days ? $0.speciesID < $1.speciesID : $0.days > $1.days }.first
        var sessionIDs = Set<UUID>()
        let validSessions = sessions.filter { session in
            cutoff >= interval.start && session.startedAt.timeIntervalSince1970.isFinite && session.startedAt <= now && session.startedAt < interval.end &&
            (session.endedAt.map { $0.timeIntervalSince1970.isFinite && $0 >= session.startedAt && $0 > interval.start } ?? session.isLive) &&
            sessionIDs.insert(session.id).inserted
        }
        let sessionGroups = Dictionary(grouping: logs.compactMap { log in log.sessionID.map { ($0, log) } }, by: { $0.0 })
        let sessionRows = validSessions.map { session in
            let entries = sessionGroups[session.id]?.map { $0.1 } ?? []
            return RecapSession(session: session, species: Set(entries.map(\.speciesID)).count, observations: entries.count)
        }.sorted { $0.species == $1.species ? $0.id.uuidString < $1.id.uuidString : $0.species > $1.species }
        // Completed-session time only. Merge overlaps, clamp sessions spanning midnight/month/year.
        let intervals = validSessions.compactMap { session -> DateInterval? in
            guard !session.isLive, let end = session.endedAt, end <= now else { return nil }
            let start = max(interval.start, session.startedAt), stop = min(end, cutoff)
            return stop > start ? DateInterval(start: start, end: stop) : nil
        }.sorted { $0.start < $1.start }
        let duration = mergedDuration(intervals)
        let sessionLookup = Dictionary(validSessions.map { ($0.id, $0) }, uniquingKeysWith: { first, _ in first })
        let placeRows = logs.map { log -> (String, String, String?, Observation) in
            let linked = log.sessionID.flatMap { sessionLookup[$0] }
            let raw = linked?.locationName ?? log.locationName
            let clean = raw.trimmingCharacters(in: .whitespacesAndNewlines)
            let name = clean.isEmpty || looksLikeCoordinates(clean) ? "Naamloze plek" : clean
            let country = ObservationCountry.normalized(linked?.countryCode ?? log.countryCode)
            // Named places, not coordinate precision or rows, determine grouping.
            let key = (country ?? "") + ":" + name.folding(options: [.caseInsensitive, .diacriticInsensitive], locale: Locale(identifier: "nl_BE"))
            return (key, name, country, log)
        }
        let places = Dictionary(grouping: placeRows, by: { $0.0 }).map { key, rows in
            RecapPlace(id: key, name: rows[0].1, countryCode: rows[0].2, observations: rows.count,
                       species: Set(rows.map { $0.3.speciesID }).count)
        }.sorted { $0.species == $1.species ? $0.id < $1.id : $0.species > $1.species }
        let countries = Dictionary(grouping: logs.compactMap { log -> (String, Observation)? in
            let linked = log.sessionID.flatMap { sessionLookup[$0] }
            return ObservationCountry.normalized(linked?.countryCode ?? log.countryCode).map { ($0, log) }
        }, by: { $0.0 }).map { code, rows in
            RecapPlace(id: code, name: ObservationCountry.name(for: code), countryCode: code,
                       observations: rows.count, species: Set(rows.map { $0.1.speciesID }).count)
        }.sorted { $0.species == $1.species ? $0.id < $1.id : $0.species > $1.species }
        let goalRows = goals.filter { $0.createdAt < interval.end && $0.createdAt <= now }.compactMap { goal -> RecapGoal? in
            let ids = Set(goal.speciesIDs)
            let row = RecapGoal(goal: goal, before: ids.intersection(previousIDs).count,
                               after: ids.intersection(Set(history.map(\.speciesID))).count)
            return row.gained > 0 ? row : nil
        }.sorted { $0.goal.name.localizedStandardCompare($1.goal.name) == .orderedAscending }
        let steps = period.isYear ? 12 : (calendar.range(of: .day, in: .month, for: interval.start)?.count ?? 31)
        let component: Calendar.Component = period.isYear ? .month : .day
        let binned = Dictionary(grouping: logs, by: { calendar.component(component, from: $0.observedAt) })
        var cumulative = Set<String>()
        let bins = (1...steps).compactMap { index -> RecapBin? in
            guard let date = calendar.date(byAdding: component, value: index - 1, to: interval.start), date <= now else { return nil }
            let entries = binned[index] ?? []; cumulative.formUnion(entries.map(\.speciesID))
            return RecapBin(id: index, date: date, observations: entries.count,
                            species: Set(entries.map(\.speciesID)).count, cumulativeSpecies: cumulative.count)
        }
        var previousObservations: Int?, previousSpecies: Int?
        // Compare only complete periods; ongoing totals are not comparable to a full previous period.
        if now >= interval.end, let prior = period.previous(calendar: calendar)?.interval(calendar: calendar) {
            let priorLogs = history.filter { $0.observedAt >= prior.start && $0.observedAt < prior.end }
            if !priorLogs.isEmpty { previousObservations = priorLogs.count; previousSpecies = Set(priorLogs.map(\.speciesID)).count }
        }
        return BirdingRecap(period: period, generatedAt: now, ongoing: now < interval.end,
            observations: logs, species: birds, newSpecies: new, returning: returning, sessions: sessionRows,
            duration: duration, activeDays: Set(logs.map { calendar.startOfDay(for: $0.observedAt) }).count,
            places: places, countries: countries, bins: bins, plants: plants.filter { inside($0.seenAt) }.sorted { $0.seenAt < $1.seenAt },
            goals: goalRows, previousObservations: previousObservations, previousSpecies: previousSpecies)
    }
    static func mergedDuration(_ intervals: [DateInterval]) -> TimeInterval {
        var total: TimeInterval = 0
        var current: DateInterval?
        for interval in intervals.sorted(by: { $0.start < $1.start }) {
            if let previous = current {
                if interval.start <= previous.end { current = DateInterval(start: previous.start, end: max(previous.end, interval.end)) }
                else { total += previous.duration; current = interval }
            } else { current = interval }
        }
        return total + (current?.duration ?? 0)
    }
    static func looksLikeCoordinates(_ value: String) -> Bool {
        value.range(of: #"^\s*[-+]?\d{1,3}(?:[.,]\d+)?\s*[,;/]\s*[-+]?\d{1,3}(?:[.,]\d+)?\s*$"#, options: .regularExpression) != nil
    }
}

/// Delivery receipts are presentation preferences, never observation or backup data.
/// January offers one year recap; December remains available in the archive.
enum RecapDelivery {
    static let preferenceKey = "presentedBirdingRecaps.v1"
    static func candidate(now: Date, delivered: Set<String>, observations: [Observation], sessions: [BirdSession],
                          plants: [NatureSeenRecord], calendar: Calendar = RecapProjection.calendar) -> RecapPeriod? {
        guard let period = RecapProjection.latestCompleted(now: now, calendar: calendar), !delivered.contains(period.id),
              let interval = period.interval(calendar: calendar) else { return nil }
        let hasActivity = observations.contains { RecapProjection.eligible($0) && $0.observedAt >= interval.start && $0.observedAt < interval.end } ||
            sessions.contains { $0.startedAt >= interval.start && $0.startedAt < interval.end } ||
            plants.contains { $0.seenAt >= interval.start && $0.seenAt < interval.end }
        return hasActivity ? period : nil
    }
    static func receipts(for period: RecapPeriod) -> Set<String> {
        period.isYear ? [period.id, RecapPeriod(year: period.year, month: 12).id] : [period.id]
    }
}
