import { useEffect, useState } from "react";
import { BookOpen, Lightbulb, RefreshCw, Calendar } from "lucide-react";
import { api } from "../api/client";
import useDocumentTitle from "../hooks/useDocumentTitle";
import Card from "../components/ui/Card";
import Button from "../components/ui/Button";
import Loader from "../components/ui/Loader";

export default function InterviewPrep() {
  useDocumentTitle("Interview Prep");
  const [mockQuestion, setMockQuestion] = useState(null);
  const [roleTips, setRoleTips] = useState(null);
  const [category, setCategory] = useState(null);
  const [loading, setLoading] = useState(false);
  const [showSample, setShowSample] = useState(false);

  useEffect(() => {
    getRandomQuestion();
  }, []);

  async function getRandomQuestion() {
    setLoading(true);
    try {
      const { data } = await api.get("/api/interview-prep/mock-interview", {
        params: { category },
      });
      setMockQuestion(data);
      setShowSample(false);
    } catch (err) {
      console.error("Failed to fetch question:", err);
      // Show sample data if backend fails
      setMockQuestion({
        category: category || "behavioral",
        question: "Tell me about a time you overcame a difficult challenge at work.",
        tips: ["Be specific", "Use the STAR method", "Focus on your role"],
        sample_answer: "In my previous role, I faced a tight deadline for a critical project...",
        common_mistakes: ["Being too vague", "Not focusing on your contribution"]
      });
    } finally {
      setLoading(false);
    }
  }

  async function getRoleTips(role) {
    setLoading(true);
    try {
      // Fetch tips for the role
      const { data } = await api.get(`/api/interview-prep/tips-by-role/${role}`);
      setRoleTips(data);

      // Also fetch a new question for this role
      const roleCategory = role.toLowerCase().replace(" ", "-");
      const questionRes = await api.get("/api/interview-prep/mock-interview", {
        params: { category: roleCategory },
      });
      setMockQuestion(questionRes.data);
      setShowSample(false);
    } catch (err) {
      console.error("Failed to fetch tips or question:", err);
      // Show sample tips
      setRoleTips({
        role: role,
        tips: [
          `Strong foundation in ${role} fundamentals`,
          "Problem-solving skills",
          "Communication and collaboration",
          "Industry knowledge"
        ]
      });
      // Show sample question for this role
      setMockQuestion({
        category: role.toLowerCase(),
        question: `Why are you interested in a ${role} role?`,
        tips: ["Be specific", "Show enthusiasm", "Connect to your skills"],
        sample_answer: `I'm interested in this role because...`,
        common_mistakes: ["Being too generic", "Not showing preparation"]
      });
    } finally {
      setLoading(false);
    }
  }

  const categories = ["behavioral", "technical", "situational", "role-specific"];

  return (
    <div className="space-y-6">
      <h2 className="font-display text-2xl font-semibold text-white">
        Interview Preparation
      </h2>

      {/* Role Tips */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {[
          "Software Engineer",
          "Product Manager",
          "Data Scientist",
          "UX Designer",
        ].map((role) => (
          <Card
            key={role}
            className="p-4 hover:border-glow-400/60 hover:bg-glow-500/10 transition cursor-pointer transform hover:scale-105"
            onClick={() => getRoleTips(role)}
          >
            <div className="flex items-center justify-between">
              <h3 className="font-medium text-white">{role}</h3>
              <Lightbulb size={18} className="text-glow-300" />
            </div>
            <p className="mt-1 text-sm text-ink-300">Click to view tips</p>
          </Card>
        ))}
      </div>

      {/* Role Tips Display */}
      {roleTips && (
        <Card className="border-glow-400/30 bg-glow-500/5 p-6">
          <h3 className="font-display text-lg font-semibold text-white mb-4">
            Tips for {roleTips.role}
          </h3>
          <ul className="space-y-2">
            {roleTips.tips.map((tip, idx) => (
              <li key={idx} className="flex gap-3 text-sm text-ink-300">
                <span className="shrink-0 text-glow-300">•</span>
                <span>{tip}</span>
              </li>
            ))}
          </ul>
        </Card>
      )}

      {/* Mock Interview */}
      <Card className="border-forecast-400/30 bg-forecast-500/5 p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-display text-lg font-semibold text-white">
            Mock Interview Question
          </h3>
          <Button
            onClick={() => {
              console.log("New Question clicked");
              getRandomQuestion();
            }}
            variant="secondary"
            size="sm"
            className="gap-2"
            disabled={loading}
          >
            <RefreshCw size={14} className={loading ? "animate-spin" : ""} /> {loading ? "Loading..." : "New Question"}
          </Button>
        </div>

        {loading ? (
          <Loader label="Loading question..." />
        ) : mockQuestion ? (
          <div className="space-y-4">
            {/* Question */}
            <div>
              <p className="text-xs font-medium text-forecast-300 mb-2">
                {mockQuestion.category.toUpperCase()}
              </p>
              <p className="font-medium text-white text-lg">
                {mockQuestion.question}
              </p>
            </div>

            {/* Tips */}
            <div className="bg-white/5 rounded-lg p-4">
              <h4 className="text-sm font-semibold text-glow-300 mb-2">
                Tips:
              </h4>
              <ul className="space-y-1.5">
                {mockQuestion.tips.map((tip, idx) => (
                  <li key={idx} className="text-sm text-ink-300 flex gap-2">
                    <span className="shrink-0">→</span>
                    <span>{tip}</span>
                  </li>
                ))}
              </ul>
            </div>

            {/* Sample Answer Toggle */}
            <button
              onClick={() => setShowSample(!showSample)}
              className="w-full text-left rounded-lg border border-glow-400/30 bg-glow-500/10 p-3 text-sm font-medium text-glow-300 hover:bg-glow-500/20 transition"
            >
              {showSample ? "Hide" : "Show"} Sample Answer
            </button>

            {/* Sample Answer */}
            {showSample && (
              <div className="bg-white/5 rounded-lg p-4 space-y-3">
                <div>
                  <h4 className="text-sm font-semibold text-forecast-300 mb-2">
                    Sample Answer:
                  </h4>
                  <p className="text-sm text-ink-300">
                    {mockQuestion.sample_answer}
                  </p>
                </div>

                <div>
                  <h4 className="text-sm font-semibold text-red-300 mb-2">
                    Common Mistakes to Avoid:
                  </h4>
                  <ul className="space-y-1.5">
                    {mockQuestion.common_mistakes.map((mistake, idx) => (
                      <li key={idx} className="text-sm text-ink-300 flex gap-2">
                        <span className="shrink-0 text-red-400">✗</span>
                        <span>{mistake}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            )}
          </div>
        ) : null}
      </Card>

      {/* Category Filter */}
      <div>
        <p className="text-sm font-medium text-ink-300 mb-3">
          Filter by category:
        </p>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => setCategory(null)}
            className={`rounded-lg px-3 py-1.5 text-sm font-medium transition ${
              category === null
                ? "bg-glow-500 text-ink-950"
                : "bg-white/10 text-ink-200 hover:bg-white/15"
            }`}
          >
            All
          </button>
          {categories.map((cat) => (
            <button
              key={cat}
              onClick={() => setCategory(cat)}
              className={`rounded-lg px-3 py-1.5 text-sm font-medium transition capitalize ${
                category === cat
                  ? "bg-glow-500 text-ink-950"
                  : "bg-white/10 text-ink-200 hover:bg-white/15"
              }`}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
