// Harbour Yoga: sign up and onboarding, after the picked fixes
import { useState } from "react";
import { Button } from "./components/ui/button";
import { Input } from "./components/ui/input";
import { Label } from "./components/ui/label";
import { Progress } from "./components/ui/progress";
import { X, Loader2 } from "lucide-react";
import { OnboardingSkeleton } from "./OnboardingSkeleton";
import { FirstClassSuggestions } from "./FirstClassSuggestions";

const STEPS = ["Account", "Your level", "Your first class"];

export default function Onboarding({ isLoading, saving }: { isLoading: boolean; saving: boolean }) {
  const [step, setStep] = useState(0);
  if (isLoading) return <OnboardingSkeleton />;

  return (
    <div className="min-h-screen bg-white p-4 motion-safe:animate-in motion-safe:fade-in">
      <button className="absolute right-2 top-2 h-11 w-11" aria-label="Close sign up" onClick={() => history.back()}>
        <X className="h-5 w-5" />
      </button>

      {/* Account creation counts as step 1 of 3 once it succeeds: real progress, not a head start for show */}
      <p className="text-sm">Step {step + 1} of {STEPS.length}: {STEPS[step]}</p>
      <Progress value={((step + 1) / STEPS.length) * 100} aria-label="Sign up progress" />

      {step === 0 && (
        <form className="space-y-4">
          <h1 className="text-3xl font-bold">Create your account</h1>
          <Button size="lg" variant="outline" className="w-full">Continue with Google</Button>
          <fieldset className="space-y-3">
            <legend className="text-lg font-semibold">Or sign up with email</legend>
            <Label htmlFor="name">Full name</Label>
            <Input id="name" autoComplete="name" />
            <Label htmlFor="email">Email</Label>
            <Input id="email" type="email" autoComplete="email" />
            <Label htmlFor="password">Password</Label>
            <Input id="password" type="password" autoComplete="new-password" />
          </fieldset>
          <label className="flex min-h-11 items-center gap-3 text-sm">
            <input type="checkbox" className="h-5 w-5" /> Send me class news (you can change this later)
          </label>
          <Button size="lg" className="w-full" disabled={saving} onClick={() => setStep(1)}>
            {saving ? <Loader2 className="motion-safe:animate-spin" aria-hidden="true" /> : null}
            <span role="status">{saving ? "Creating your account" : "Create account"}</span>
          </Button>
        </form>
      )}

      {step === 1 && (
        <div className="rounded-md border bg-slate-50 p-4">
          <h2 className="text-lg font-semibold">Pick your level</h2>
          <Button size="lg" className="w-full" onClick={() => setStep(2)}>Next</Button>
        </div>
      )}

      {step === 2 && (
        <div>
          <h2 className="text-2xl font-semibold">You're in. Here are three classes that fit your level this week</h2>
          <FirstClassSuggestions />
          <Button size="lg" className="w-full">Book my first class</Button>
        </div>
      )}
    </div>
  );
}
