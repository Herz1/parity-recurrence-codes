// Exact exhaustive census for the recurrence-code construction in MO 518117.
// C++17, standard library only. Seeds and matrix indices are zero-based here.
//
// Build: g++ -O2 -std=c++17 src/scan.cpp -o /tmp/parity-code-scan
// Run:   /tmp/parity-code-scan --full --out data
//
// With --full: scan the first 100 primes >= 11 and first 100 composites >= 4,
// every ordered seed pair, using the row-major convention. Small row/column
// censuses and modulus-17 certificates are always generated.

#include <algorithm>
#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace fs = std::filesystem;

int popcount(unsigned int x) {
    int count = 0;
    while (x != 0) {
        x &= x - 1;
        ++count;
    }
    return count;
}

struct Code {
    int distance;
    unsigned int minimum_message;
    unsigned int minimum_word;
};

Code evaluate(int modulus, int a, int b, bool column_major) {
    // A signed 64-bit intermediate makes negative remainders unambiguous.
    // The generated census has m <= 569, comfortably inside these bounds.
    std::array<std::int64_t, 20> sequence{};
    sequence[0] = a;
    sequence[1] = b;
    for (int t = 2; t < 20; ++t) {
        std::int64_t value = sequence[t - 2] - sequence[t - 1] * sequence[t - 1];
        value %= modulus;
        if (value < 0) value += modulus;
        sequence[t] = value;
    }

    std::array<unsigned int, 4> parity_rows{};
    for (int i = 0; i < 4; ++i) {
        for (int j = 0; j < 5; ++j) {
            int index = column_major ? 4 * j + i : 5 * i + j;
            parity_rows[i] |= static_cast<unsigned int>(sequence[index] % 2) << j;
        }
    }

    // Each subset parity is obtained from a smaller subset by adding one row.
    // The first four word bits are exactly the four message bits.
    std::array<unsigned int, 16> parities{};
    Code result{10, 0, 0};
    for (unsigned int message = 1; message < 16; ++message) {
        unsigned int low_bit = message & (~message + 1u);
        int row = 0;
        while ((1u << row) != low_bit) ++row;
        parities[message] = parities[message ^ low_bit] ^ parity_rows[row];
        unsigned int word = message | (parities[message] << 4);
        int weight = popcount(word);
        if (weight < result.distance) result = {weight, message, word};
    }
    if (result.distance < 1 || result.distance > 4) {
        throw std::runtime_error("Unexpected distance outside 1..4.");
    }
    return result;
}

bool is_prime(int n) {
    if (n < 2) return false;
    for (int d = 2; d <= n / d; ++d) if (n % d == 0) return false;
    return true;
}

struct Census {
    int modulus;
    std::string kind;
    int index;
    std::array<std::uint64_t, 5> counts{};
    int maximum = 0;
    int best_a = -1;
    int best_b = -1;
    int first_d4_a = -1;
    int first_d4_b = -1;
};

Census census(int modulus, const std::string& kind, int index, bool column_major) {
    Census output{modulus, kind, index};
    for (int a = 0; a < modulus; ++a) {
        for (int b = 0; b < modulus; ++b) {
            Code code = evaluate(modulus, a, b, column_major);
            ++output.counts[code.distance];
            if (code.distance > output.maximum) {
                output.maximum = code.distance;
                output.best_a = a;
                output.best_b = b;
            }
            if (code.distance == 4 && output.first_d4_a < 0) {
                output.first_d4_a = a;
                output.first_d4_b = b;
            }
        }
    }
    return output;
}

std::ofstream output_file(const fs::path& path) {
    std::ofstream stream(path);
    if (!stream) throw std::runtime_error("Cannot open output: " + path.string());
    stream.exceptions(std::ios::badbit | std::ios::failbit);
    return stream;
}

void csv_header(std::ostream& stream) {
    stream << "modulus,kind,index,layout,seed_count,d1,d2,d3,d4,max_distance,best_a,best_b,first_d4_a,first_d4_b\n";
}

void csv_row(std::ostream& stream, const Census& row, const std::string& layout) {
    stream << row.modulus << ',' << row.kind << ',' << row.index << ',' << layout
           << ',' << static_cast<std::uint64_t>(row.modulus) * row.modulus;
    for (int d = 1; d <= 4; ++d) stream << ',' << row.counts[d];
    stream << ',' << row.maximum << ',' << row.best_a << ',' << row.best_b
           << ',' << row.first_d4_a << ',' << row.first_d4_b << '\n';
}

void write_certificate(const fs::path& directory, bool column_major) {
    std::string layout = column_major ? "column" : "row";
    auto stream = output_file(directory / ("m17_" + layout + "_certificate.csv"));
    stream << "a,b,message,weight,word\n";
    for (int a = 0; a < 17; ++a) {
        for (int b = 0; b < 17; ++b) {
            Code result = evaluate(17, a, b, column_major);
            stream << a << ',' << b << ',' << result.minimum_message << ','
                   << result.distance << ',' << result.minimum_word << '\n';
        }
    }
}

int main(int argc, char** argv) {
    try {
        bool full = false;
        fs::path directory = "data";
        for (int i = 1; i < argc; ++i) {
            std::string arg = argv[i];
            if (arg == "--full") full = true;
            else if (arg == "--out" && i + 1 < argc) directory = argv[++i];
            else if (arg == "--help") {
                std::cout << "Usage: scan [--full] [--out DIRECTORY]\n";
                return 0;
            } else throw std::runtime_error("Unknown or incomplete argument: " + arg);
        }
        fs::create_directories(directory);
        {
            auto stream = output_file(directory / "small_census.csv");
            csv_header(stream);
            for (bool column : {false, true}) {
                for (int modulus = 2; modulus <= 31; ++modulus) {
                    csv_row(stream, census(modulus, "small", modulus - 1, column),
                            column ? "column" : "row");
                }
            }
        }
        write_certificate(directory, false);
        write_certificate(directory, true);

        if (full) {
            std::vector<Census> all;
            for (const std::string kind : {"prime", "composite"}) {
                int found = 0;
                for (int modulus = kind == "prime" ? 11 : 4; found < 100; ++modulus) {
                    bool qualifies = kind == "prime" ? is_prime(modulus) : !is_prime(modulus);
                    if (qualifies) {
                        ++found;
                        all.push_back(census(modulus, kind, found, false));
                    }
                }
            }
            auto stream = output_file(directory / "full_census.csv");
            csv_header(stream);
            int prime_successes = 0;
            int composite_successes = 0;
            std::uint64_t total_seeds = 0;
            for (const Census& row : all) {
                csv_row(stream, row, "row");
                total_seeds += static_cast<std::uint64_t>(row.modulus) * row.modulus;
                if (row.maximum == 4) {
                    if (row.kind == "prime") ++prime_successes;
                    else ++composite_successes;
                }
            }
            auto summary = output_file(directory / "scan_summary.json");
            summary << "{\n"
                    << "  \"schema_version\": 1,\n"
                    << "  \"layout\": \"row\",\n"
                    << "  \"seed_inclusion\": true,\n"
                    << "  \"prime_start\": " << all[0].modulus << ",\n"
                    << "  \"prime_end\": " << all[99].modulus << ",\n"
                    << "  \"prime_count\": 100,\n"
                    << "  \"prime_distance_four\": " << prime_successes << ",\n"
                    << "  \"composite_start\": " << all[100].modulus << ",\n"
                    << "  \"composite_end\": " << all[199].modulus << ",\n"
                    << "  \"composite_count\": 100,\n"
                    << "  \"composite_distance_four\": " << composite_successes << ",\n"
                    << "  \"total_ordered_seeds\": " << total_seeds << "\n}\n";
            std::cout << "Full census: primes " << all[0].modulus << ".." << all[99].modulus
                      << ", " << prime_successes << "/100 reach d=4; composites "
                      << all[100].modulus << ".." << all[199].modulus << ", "
                      << composite_successes << "/100 reach d=4; " << total_seeds
                      << " ordered seeds evaluated.\n";
        }
        std::cout << "Small census: both layouts, every seed for m=2..31.\n"
                  << "Certificates: every one of the 289 seeds modulo 17, both layouts.\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
