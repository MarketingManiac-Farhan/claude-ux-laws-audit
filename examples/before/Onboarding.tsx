// Harbour Yoga: sign up and onboarding (fictional studio, written to show common problems)
import { useState } from "react";
import { Button } from "./components/ui/button";
import { Input } from "./components/ui/input";
import { X, Loader2 } from "lucide-react";

export default function Onboarding({ isLoading }: { isLoading: boolean }) {
  const [step, setStep] = useState(0);
  if (isLoading) return null;

  return (
    <div className="min-h-screen bg-white p-[13px] animate-bounce">
      <button className="absolute right-2 top-2 h-6 w-6" onClick={() => history.back()}>
        <X className="h-4 w-4" />
      </button>

      {step === 0 && (
        <form className="space-y-2">
          <h1 className="text-[27px] font-bold text-indigo-600">Create your account</h1>
          <Input placeholder="First name" />
          <Input placeholder="Last name" />
          <Input placeholder="Email" type="email" />
          <Input placeholder="Phone" type="tel" />
          <Input placeholder="Password" type="password" />
          <Input placeholder="Confirm password" type="password" />
          <Input placeholder="Date of birth" />
          <Input placeholder="Postcode" />
          <Input placeholder="How did you hear about us?" />
          <Input placeholder="Emergency contact" />
          <label className="text-[13px]">
            <input type="checkbox" className="h-4 w-4" /> Send me offers
          </label>
          <div className="flex gap-2">
            <Button size="sm" onClick={() => setStep(1)}>Create account</Button>
            <Button size="sm" className="bg-emerald-600">Continue with Google</Button>
          </div>
        </form>
      )}

      {step === 1 && (
        <div className="border-l-4 border-indigo-500 p-4">
          <p className="text-[15px]">Pick your level</p>
          <Loader2 className="animate-spin" />
          <a className="btn h-8 bg-indigo-600" onClick={() => setStep(2)}>Next</a>
        </div>
      )}

      {step === 2 && (
        <div className="text-center">
          <p className="text-[17px]">Complete!</p>
          <Button size="sm">OK</Button>
        </div>
      )}
    </div>
  );
}
