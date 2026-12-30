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
        var dates: [Date] = []
        for observation in observations where eligible(observation) { dates.append(observation.observedAt) }
        for session in sessions { dates.append(session.startedAt) }
        for plant in plants { dates.append(plant.seenAt) }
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
        guard let interval = period.interval(calendar: calendar) else { preconditionFailure("Invalid recap period") }
        let history: [Observation] = recordedHistory(observations, endingBefore: interval.end, now: now)
        let logs: [Observation] = history.filter { $0.observedAt >= interval.start }
        let before: [Observation] = history.filter { $0.observedAt < interval.start }
        let previousIDs: Set<String> = speciesIDs(in: before)
        let birds: [RecapSpecies] = speciesRows(logs)
        let newIDs: [String] = newSpeciesIDs(birds, excluding: previousIDs)
        let returning: RecapReturn? = returningSpecies(birds, before: before, calendar: calendar)
        let validSessions: [BirdSession] = overlappingSessions(sessions, interval: interval, now: now)
        let summarizedSessions: [RecapSession] = sessionRows(validSessions, logs: logs)
        let duration: TimeInterval = sessionDuration(validSessions, interval: interval, now: now)
        let locations: RecapLocations = locationRows(logs, sessions: validSessions)
        let summarizedGoals: [RecapGoal] = goalRows(goals, history: history, previousIDs: previousIDs, interval: interval, now: now)
        let bins: [RecapBin] = activityBins(logs, period: period, interval: interval, now: now, calendar: calendar)
        let markedPlants: [NatureSeenRecord] = plantRows(plants, interval: interval, now: now)
        let comparison: RecapCounts? = previousCounts(period, history: history, interval: interval, now: now, calendar: calendar)
        var activeDays = Set<Date>()
        for log in logs { activeDays.insert(calendar.startOfDay(for: log.observedAt)) }
        return BirdingRecap(period: period, generatedAt: now, ongoing: now < interval.end,
            observations: logs, species: birds, newSpecies: newIDs, returning: returning, sessions: summarizedSessions,
            duration: duration, activeDays: activeDays.count,
            places: locations.places, countries: locations.countries, bins: bins, plants: markedPlants,
            goals: summarizedGoals, previousObservations: comparison?.observations, previousSpecies: comparison?.species)
    }

    // Keep collection transformations and comparators separately typed. A single
    // map/sorted/compactMap chain exceeded the Swift type-checker's expression budget.
    private static func recordedHistory(_ observations: [Observation], endingBefore end: Date, now: Date) -> [Observation] {
        var ordered: [Observation] = []
        for observation in observations {
            guard eligible(observation) else { continue }
            guard observation.observedAt <= now, observation.observedAt < end else { continue }
            ordered.append(observation)
        }
        ordered.sort(by: earlierObservation)
        var seen = Set<UUID>()
        var result: [Observation] = []
        for observation in ordered where seen.insert(observation.id).inserted { result.append(observation) }
        return result
    }

    private static func earlierObservation(_ left: Observation, _ right: Observation) -> Bool {
        if left.observedAt != right.observedAt { return left.observedAt < right.observedAt }
        return left.id.uuidString < right.id.uuidString
    }

    private static func speciesIDs(in logs: [Observation]) -> Set<String> {
        var ids = Set<String>()
        for log in logs { ids.insert(log.speciesID) }
        return ids
    }

    private static func speciesRows(_ logs: [Observation]) -> [RecapSpecies] {
        let grouped: [String: [Observation]] = Dictionary(grouping: logs, by: \.speciesID)
        var result: [RecapSpecies] = []
        for (id, entries) in grouped {
            guard let first = entries.first else { continue }
            var sessionIDs = Set<UUID>()
            for entry in entries {
                if let sessionID = entry.sessionID { sessionIDs.insert(sessionID) }
            }
            let row = RecapSpecies(id: id, observations: entries.count, sessions: sessionIDs.count, firstDate: first.observedAt)
            result.append(row)
        }
        result.sort(by: moreObservations)
        return result
    }

    private static func moreObservations(_ left: RecapSpecies, _ right: RecapSpecies) -> Bool {
        if left.observations != right.observations { return left.observations > right.observations }
        return left.id < right.id
    }

    private static func earlierSpecies(_ left: RecapSpecies, _ right: RecapSpecies) -> Bool {
        if left.firstDate != right.firstDate { return left.firstDate < right.firstDate }
        return left.id < right.id
    }

    private static func newSpeciesIDs(_ birds: [RecapSpecies], excluding previousIDs: Set<String>) -> [String] {
        var firsts: [RecapSpecies] = []
        for bird in birds where !previousIDs.contains(bird.id) { firsts.append(bird) }
        firsts.sort(by: earlierSpecies)
        return firsts.map(\.id)
    }

    private static func returningSpecies(_ birds: [RecapSpecies], before: [Observation], calendar: Calendar) -> RecapReturn? {
        var lastBefore: [String: Date] = [:]
        // History arrives in chronological order, including deterministic ties.
        for observation in before { lastBefore[observation.speciesID] = observation.observedAt }
        var best: RecapReturn?
        for bird in birds {
            guard let prior = lastBefore[bird.id] else { continue }
            let difference = calendar.dateComponents([.day], from: prior, to: bird.firstDate)
            guard let days = difference.day, days >= 180 else { continue }
            if let current = best {
                if days < current.days { continue }
                if days == current.days && bird.id >= current.speciesID { continue }
            }
            best = RecapReturn(speciesID: bird.id, days: days, date: bird.firstDate)
        }
        return best
    }

    private static func overlappingSessions(_ sessions: [BirdSession], interval: DateInterval, now: Date) -> [BirdSession] {
        guard min(now, interval.end) >= interval.start else { return [] }
        var seen = Set<UUID>()
        var result: [BirdSession] = []
        for session in sessions {
            guard session.startedAt.timeIntervalSince1970.isFinite else { continue }
            guard session.startedAt <= now, session.startedAt < interval.end else { continue }
            if let end = session.endedAt {
                guard end.timeIntervalSince1970.isFinite else { continue }
                guard end >= session.startedAt, end > interval.start else { continue }
            } else if !session.isLive { continue }
            guard seen.insert(session.id).inserted else { continue }
            result.append(session)
        }
        return result
    }

    private static func sessionRows(_ sessions: [BirdSession], logs: [Observation]) -> [RecapSession] {
        var grouped: [UUID: [Observation]] = [:]
        for log in logs {
            guard let id = log.sessionID else { continue }
            grouped[id, default: []].append(log)
        }
        var result: [RecapSession] = []
        for session in sessions {
            let entries: [Observation] = grouped[session.id] ?? []
            let row = RecapSession(session: session, species: speciesIDs(in: entries).count, observations: entries.count)
            result.append(row)
        }
        result.sort(by: richerSession)
        return result
    }

    private static func richerSession(_ left: RecapSession, _ right: RecapSession) -> Bool {
        if left.species != right.species { return left.species > right.species }
        return left.id.uuidString < right.id.uuidString
    }

    private static func sessionDuration(_ sessions: [BirdSession], interval: DateInterval, now: Date) -> TimeInterval {
        // Only completed-session time; clip to the period and merge overlaps.
        let cutoff = min(now, interval.end)
        var intervals: [DateInterval] = []
        for session in sessions {
            guard !session.isLive, let end = session.endedAt, end <= now else { continue }
            let start = max(interval.start, session.startedAt)
            let stop = min(end, cutoff)
            guard stop > start else { continue }
            intervals.append(DateInterval(start: start, end: stop))
        }
        return mergedDuration(intervals)
    }

    private struct RecapPlaceBucket {
        let name: String
        let countryCode: String?
        var observations = 0
        var speciesIDs = Set<String>()
        mutating func add(_ log: Observation) {
            observations += 1
            speciesIDs.insert(log.speciesID)
        }
        func row(id: String) -> RecapPlace {
            RecapPlace(id: id, name: name, countryCode: countryCode, observations: observations, species: speciesIDs.count)
        }
    }
    private struct RecapLocations { let places: [RecapPlace]; let countries: [RecapPlace] }

    private static func locationRows(_ logs: [Observation], sessions: [BirdSession]) -> RecapLocations {
        var sessionLookup: [UUID: BirdSession] = [:]
        for session in sessions { sessionLookup[session.id] = session }
        var places: [String: RecapPlaceBucket] = [:]
        var countries: [String: RecapPlaceBucket] = [:]
        for log in logs {
            var linked: BirdSession?
            if let sessionID = log.sessionID { linked = sessionLookup[sessionID] }
            let raw: String = linked?.locationName ?? log.locationName
            let clean = raw.trimmingCharacters(in: .whitespacesAndNewlines)
            let name: String = clean.isEmpty || looksLikeCoordinates(clean) ? "Naamloze plek" : clean
            let code: String? = ObservationCountry.normalized(linked?.countryCode ?? log.countryCode)
            let normalizedName = name.folding(options: [.caseInsensitive, .diacriticInsensitive], locale: Locale(identifier: "nl_BE"))
            let key: String = (code ?? "") + ":" + normalizedName
            places[key, default: RecapPlaceBucket(name: name, countryCode: code)].add(log)
            if let code {
                let countryName: String = ObservationCountry.name(for: code)
                countries[code, default: RecapPlaceBucket(name: countryName, countryCode: code)].add(log)
            }
        }
        let placeRows: [RecapPlace] = sortedPlaces(places)
        let countryRows: [RecapPlace] = sortedPlaces(countries)
        return RecapLocations(places: placeRows, countries: countryRows)
    }

    private static func sortedPlaces(_ groups: [String: RecapPlaceBucket]) -> [RecapPlace] {
        var result: [RecapPlace] = []
        for (id, bucket) in groups { result.append(bucket.row(id: id)) }
        result.sort(by: richerPlace)
        return result
    }

    private static func richerPlace(_ left: RecapPlace, _ right: RecapPlace) -> Bool {
        if left.species != right.species { return left.species > right.species }
        return left.id < right.id
    }

    private static func goalRows(_ goals: [BirdGoal], history: [Observation], previousIDs: Set<String>,
                                 interval: DateInterval, now: Date) -> [RecapGoal] {
        let historyIDs: Set<String> = speciesIDs(in: history)
        var result: [RecapGoal] = []
        for goal in goals {
            guard goal.createdAt < interval.end, goal.createdAt <= now else { continue }
            let ids = Set<String>(goal.speciesIDs)
            let before: Int = ids.intersection(previousIDs).count
            let after: Int = ids.intersection(historyIDs).count
            let row = RecapGoal(goal: goal, before: before, after: after)
            if row.gained > 0 { result.append(row) }
        }
        result.sort(by: earlierGoalName)
        return result
    }

    private static func earlierGoalName(_ left: RecapGoal, _ right: RecapGoal) -> Bool {
        left.goal.name.localizedStandardCompare(right.goal.name) == .orderedAscending
    }

    private static func activityBins(_ logs: [Observation], period: RecapPeriod, interval: DateInterval,
                                     now: Date, calendar: Calendar) -> [RecapBin] {
        let steps: Int
        let component: Calendar.Component
        if period.isYear { steps = 12; component = .month }
        else { steps = calendar.range(of: .day, in: .month, for: interval.start)?.count ?? 31; component = .day }
        var grouped: [Int: [Observation]] = [:]
        for log in logs {
            let index: Int = calendar.component(component, from: log.observedAt)
            grouped[index, default: []].append(log)
        }
        var result: [RecapBin] = []
        var cumulative = Set<String>()
        for index in 1...steps {
            guard let date = calendar.date(byAdding: component, value: index - 1, to: interval.start), date <= now else { continue }
            let entries: [Observation] = grouped[index] ?? []
            let ids: Set<String> = speciesIDs(in: entries)
            cumulative.formUnion(ids)
            let bin = RecapBin(id: index, date: date, observations: entries.count, species: ids.count, cumulativeSpecies: cumulative.count)
            result.append(bin)
        }
        return result
    }

    private static func plantRows(_ plants: [NatureSeenRecord], interval: DateInterval, now: Date) -> [NatureSeenRecord] {
        var result: [NatureSeenRecord] = []
        for plant in plants {
            guard plant.seenAt >= interval.start, plant.seenAt < interval.end, plant.seenAt <= now else { continue }
            result.append(plant)
        }
        result.sort { (left: NatureSeenRecord, right: NatureSeenRecord) in left.seenAt < right.seenAt }
        return result
    }

    private struct RecapCounts { let observations: Int; let species: Int }
    private static func previousCounts(_ period: RecapPeriod, history: [Observation], interval: DateInterval,
                                       now: Date, calendar: Calendar) -> RecapCounts? {
        // An ongoing period is not comparable to an entire previous period.
        guard now >= interval.end else { return nil }
        guard let previousPeriod = period.previous(calendar: calendar) else { return nil }
        guard let prior = previousPeriod.interval(calendar: calendar) else { return nil }
        var logs: [Observation] = []
        for log in history where log.observedAt >= prior.start && log.observedAt < prior.end { logs.append(log) }
        guard !logs.isEmpty else { return nil }
        return RecapCounts(observations: logs.count, species: speciesIDs(in: logs).count)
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
        for observation in observations {
            guard RecapProjection.eligible(observation) else { continue }
            if observation.observedAt >= interval.start && observation.observedAt < interval.end { return period }
        }
        for session in sessions where session.startedAt >= interval.start && session.startedAt < interval.end { return period }
        for plant in plants where plant.seenAt >= interval.start && plant.seenAt < interval.end { return period }
        return nil
    }
    static func receipts(for period: RecapPeriod) -> Set<String> {
        period.isYear ? [period.id, RecapPeriod(year: period.year, month: 12).id] : [period.id]
    }
}
