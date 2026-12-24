"use client";
import { Button } from "@/components/ui/button";
export default function RouteError({reset}: {error: Error; reset: () => void}) {
  return <section className="panel empty" role="alert"><h1>This page couldn’t load</h1><p>Retry to reload this view.</p><Button onClick={reset}>Try again</Button></section>;
}
