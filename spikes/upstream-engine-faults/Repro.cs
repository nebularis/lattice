// SPDX-License-Identifier: MPL-2.0
#:package dotNetRdf.Core@3.5.2
using System.Diagnostics;
using VDS.RDF;
using VDS.RDF.Parsing;
using VDS.RDF.Query;
using VDS.RDF.Query.Datasets;

const string E = "http://example.org/";
var g = new Graph();
INode P = g.CreateUriNode(new Uri(E + "p")), M = g.CreateUriNode(new Uri(E + "m")), S = g.CreateUriNode(new Uri(E + "s"));
for (int i = 0; i < 400; i++)
{
    var node = g.CreateUriNode(new Uri($"{E}n{i}"));
    g.Assert(node, M, S);
    if (i > 0) g.Assert(node, P, g.CreateUriNode(new Uri($"{E}n{(i - 1) / 4}")));
}
var chain = $"?r <{E}p> ?u1 . ?u1 <{E}p> ?u2 . ?u2 <{E}p> ?u3 . ?u3 <{E}p> <{E}n0> . ?u1 <{E}m> <{E}s> . ?u2 <{E}m> <{E}s> . ?u3 <{E}m> <{E}s> .";
var store = new TripleStore();
store.Add(g);
var processor = new LeviathanQueryProcessor(new InMemoryDataset(store, g.Name));
foreach (var text in new[] { $"SELECT (COUNT(*) AS ?c) WHERE {{ {{ {chain} }} UNION {{ BIND(1 AS ?z) }} }}", $"SELECT (COUNT(*) AS ?c) WHERE {{ {{ BIND(1 AS ?z) }} UNION {{ {chain} }} }}" })
{
    var q = new SparqlQueryParser().ParseFromString(text);
    var sw = Stopwatch.StartNew();
    var rs = (SparqlResultSet)processor.ProcessQuery(q);
    Console.WriteLine($"{sw.Elapsed.TotalSeconds:F3}s {rs[0]["c"]} {q.ToAlgebra()}");
}
// Both print 257. The second took 1.7 seconds where the first took 0.03, which includes the first query's start-up.
