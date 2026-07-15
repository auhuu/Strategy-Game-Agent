import { TaskResultPage } from "@/components/task-result-page";

export default function RunResultRoute({ params }: { params: { id: string } }) {
  return <TaskResultPage taskId={params.id} />;
}
